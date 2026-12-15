from pathlib import Path
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib,itertools,json,os,re
from recover import data,dump,sha
R=Path(os.getenv("VM_ROOT",".."))
D=Path(os.getenv("VOY_MARG_DATA","../../voy_marginal"))
def load(name):
    v=next((v for v in json.loads(Path('SOURCES.json').read_text()).values() if v.get('path')==name),None)
    if not v:raise KeyError(name)
    d=R/name
    b=d.read_bytes()
    assert hashlib.sha256(b).hexdigest()==v['sha256']
    return b.decode('latin1').splitlines()
def side(f):
    return re.sub(r'(\d[rv])\d+$',r'\1',f)
def present(rows):
    return {f:side(f) for f,l,k,i,t in rows}
def read(f):
    ans=[]
    for i,s in enumerate(load(f),1):
        if not s.startswith('<f')or '.' not in s.split('>')[0]: continue
        hit=re.fullmatch(r'<(f(?:Ros|\d+[rv]\d*))\.(\d+),.(\w+)>\s*(.*?)\s*',s)
        assert hit,s
        face,no,kind,t=hit.groups()
        t=re.sub('<[~-]>','.',t)
        t=re.sub('<[^>]*>','',t)
        if not set(t).isdisjoint(' <>'):raise ValueError(t)
        ans.append((face,int(no),kind,i,t))
    return ans
def words(t,mode):
    wds=t.replace(',', '.'if mode=='split'else '').split('.')
    return tuple(w if re.fullmatch('[a-z]+',w) else '?'for w in wds if w)
def variants(z,f='eva'):
    w=tuple(z[f].split())
    return dict(fwd=w,revw=w[::-1],revchar=tuple(x[::-1]for x in w[::-1]))
def panelok(f):return f in {'f85v','f86r'}
def folded(f):return 'fRos' if panelok(f) else side(f)
def sig(rows):
    return hashlib.sha256(dump(rows).encode()).hexdigest()
def index(rows,mode):
    byline=defaultdict(set); bypanel=defaultdict(set); byside=defaultdict(set)
    counts=Counter(); forms=set(); wildcard=defaultdict(list);lexside=defaultdict(set)
    for f,l,k,i,t in rows:
        ws=words(t,mode)
        counts.update(w for w in ws if w!='?')
        forms.update(w for w in ws if w!='?')
        for w in ws:
            if w!='?':lexside[side(f)].add(w)
        for j in range(len(ws)):
            for u in range(j+1,min(j+8,len(ws))+1):
                q=ws[j:u]
                if '?'in q:
                    wildcard[len(q)].append((f,l,q))
                    continue
                byline[f,l].add(q)
                bypanel[q].add(f)
                byside[q].add(side(f))
    return byline,bypanel,byside,counts,forms,lexside,wildcard
def lower_stream(t):
    return re.sub('[^a-z]','',t)
def options(t):
    # All IVTFF readings in one bracket; one transition per possible rendering.
    t=re.sub('@[0-9]+;','?',t)
    t=re.sub("[{}']",'',t)
    t=re.sub('[.,]','',t)
    for m in re.finditer(r'\[([^\]]*)\]|(.)',t):
        o=m.group(1)
        if o is None:
            c=m.group(2)
            assert c in 'abcdefghijklmnopqrstuvwxyz?I', (c,t)
            yield (c if c!='I'else '?',)
        else:
            choices=tuple(o.split(':'))
            assert all(re.fullmatch(r'[a-z?]*',w) for w in choices), (t,choices)
            yield choices
def masks(patterns):
    start=0; em=0; out={};alphabet=defaultdict(int);ix=0
    for pat in sorted(set(patterns)):
        assert re.fullmatch('[a-z]+',pat)
        start |= 1<<ix
        for a in pat:
            alphabet[a]|=1<<ix; alphabet['?']|=1<<ix;ix+=1
        out[1<<(ix-1)]=pat;em|=1<<(ix-1);ix+=1
    return start,em,out,alphabet
def scan(toks,pat,stretch=False):
    start,em,out,lex=pat
    state=found=0
    for choices in toks:
        after=0
        for ch in choices:
            m=state
            for c in ch:
                if c=='?'and stretch:
                    for _ in range(3):
                        m|=((m<<1)|start)&lex[c];found|=m&em
                else:
                    m=((m<<1)|start)&lex[c];found|=m&em
            after |= m
        state=after
    return {p for b,p in out.items() if found&b}
def quickcheck():
    for toks in [[('ab','ac'),('b',),('?',)],[('d',),('','io'),('t','a')],[('?','i'),('c',),('ab','b')]]:
        pts={''.join(p)for n in range(1,5)for p in itertools.product('abcditox',repeat=n)}
        for wide in [False,True]:
            found=scan(toks,masks(pts),wide)
            ss={''.join(a)for a in itertools.product(*toks)}
            want={p for p in pts if any(re.search(p,s) for s in [s for s in ss if '?'not in s])}
            # Enumerate all substitutions of the one '?' explicitly.
            for s in ss:
                for w in (['']if '?'not in s else [''.join(x) for n in ([0,1,2,3]if wide else [1])for x in itertools.product('abcditox',repeat=n)]):
                    z=s.replace('?',w)
                    want.update(z[i:j]for i in range(len(z)) for j in range(i+1,min(i+4,len(z))+1))
            assert want==found, (len(want),len(found),next(iter(want^found),''))
def collect(rows,patterns):
    ftxt=defaultdict(list); stem=defaultdict(list)
    for f,l,k,i,t in rows:ftxt[f].append(t);stem[side(f)].append(t)
    mats=masks(patterns)
    out={}
    for mode,store in [('panel',ftxt),('face',stem)]:
        mm={};ms=defaultdict(set)
        for f,ls in store.items():
            s=''.join(ls)
            mm[f]=lower_stream(s)
            for z in scan(options(s),mats):ms['cond',z].add(f)
            for z in scan(options(s),mats,True):ms['wide',z].add(f)
            for z in set(patterns):
                if z in mm[f]:ms['literal',z].add(f)
        out[mode]=ms
    return out
def choose(rows,Z,mode,other=False):
    # File line = physical text file line (incl. comments), start = 1-based nonempty token ordinal including barriers
    lookup=defaultdict(list)
    for f,l,k,i,t in rows:
        if not other and k!='P0':continue
        lookup[side(f)if other else f].append((f,l,k,i,t))
    result=[]
    for z in Z:
        n=z['id'];m=len(z['eva'].split());panel=z['folio']
        seq=[]
        for f,l,k,i,t in lookup[folded(panel)if other else panel]:
            ws=words(t,mode)
            for j in range(len(ws)-m+1):
                q=ws[j:j+m]
                if '?'in q:continue
                key=sha(f'Oghur44|{n}|{i}|{j+1}')
                seq.append((key,(n,f,l,k,i,j+1,q)))
        if seq:result.append(min(seq)[1])
    return result
def assess(sample,db):
    byline,bypanel,byside,counts,forms,lexside,wc=db
    rec=[]
    for j,(n,f,l,k,i,ix,q) in enumerate(sample):
        alt=next(sample[jj%len(sample)]for jj in range(j+1,j+len(sample)) if side(sample[jj%len(sample)][1])!=side(f))
        rec.append(dict(id=n,fol=f,loc=l,kind=k,file_line=i,ordinal=ix,words=len(q),signature=sha(' '.join(q)),
                 locus=q in byline.get((f,l),set()),panel=f in bypanel.get(q,set()),face=side(f)in byside.get(q,set()),
                 neg_row=alt[0],negative_face=side(alt[1])in byside.get(q,set()),negative_panel=alt[1]in bypanel.get(q,set())))
    return dict(n=len(rec),**{k:sum(x[k] for x in rec)for k in ['locus','panel','face','negative_face','negative_panel']},rows=rec)
def match(w,p,db,flats):
    byline,bypanel,byside,counts,forms,lexside,wc=db
    fs=folded(p)
    result=dict(panel=p in bypanel.get(w,set()),face=fs in byside.get(w,set()),book=bool(bypanel.get(w)),
        individual_face=all(u in lexside[fs] for u in w),individual_book=all(u in forms for u in w),
        slots_face=sum(u in lexside[fs]for u in w),slots_book=sum(u in forms for u in w))
    x=''.join(w)
    # Whole-token wildcard sensitivity: any originally unclear group can equal one whole target token.
    if not result['book']:
        wild=[(f,l,gi.count('?'))for f,l,gi in wc[len(w)] if all(a=='?'or a==b for a,b in zip(gi,w))]
    else:wild=[]
    result['wild_book']=bool(wild)or result['book']
    result['wild_face']=any(side(f)==fs for f,l,u in wild)or result['face']
    if wild:result['wild_min']=min(n for f,l,n in wild)
    for key in ['literal','cond','wide']:
        result[key+'_panel']=p in flats['panel'][key,x]
        result[key+'_face']=fs in flats['face'][key,x]
        result[key+'_book']=bool(flats['face'][key,x])
    return result
def main():
    A,B,Z=data()
    quickcheck()
    out={}
    allsrc=[(nm,w)for nm in ['eva','glyph','eva0','glyph0']for w in Z if w[nm]]
    patterns={''.join(q)for nm,z in allsrc for v,q in variants(z,nm).items()}
    src={'zl':'ZL3b-n.txt','it':'calendar/IT2a-n.txt','rf':'calendar/RF1b-er.txt'}
    docs={k:read(v)for k,v in src.items()}
    for name,rows in docs.items():
        panel=present(rows);flat=collect(rows,patterns)
        meta=dict(rows=len(rows),panels=len(panel),literal_panel=sum(z['folio'] in panel for z in Z),
                  same_side=sum(side(z['folio']) in panel.values()for z in Z),same_face_bridge=sum(folded(z['folio'])in panel.values()for z in Z),
                  absent=[z['id']for z in Z if z['folio']not in panel])
        out[name]=dict(meta=meta)
        for mode in ['split','join']:
            db=index(rows,mode)
            refs={'P0':assess(choose(docs['zl'],Z,mode),db),'all':assess(choose(docs['zl'],Z,mode,True),db)}
            ans=[]
            for nm,z in allsrc:
                for v,q in variants(z,nm).items():
                    a=match(q,z['folio'],db,flat)
                    ans.append(dict(id=z['id'],column=nm,view=v,panel_name=z['folio'],length=len(q),screened=not z['cross'] and not z['seen'],
                                    direct=z['adjoins_number'] and not z['cross'],**a))
            primary=[a for a in ans if a['column']=='eva'and a['view']=='fwd']
            keys=[k for k,v in primary[0].items()if type(v)==bool]
            keys+=['length','slots_face','slots_book']
            def summary(xx):
                return dict(n=len(xx),**{k:sum(a[k]for a in xx)for k in keys})
            groups={s:summary([a for a in ans if a['column']==s and a['view']=='fwd'])for s in ['eva','glyph','eva0','glyph0']}
            groups['unseen_clean']=summary([a for a in primary if a['screened']])
            groups['direct']=summary([a for a in primary if a['direct']])
            groups['any']=summary(ans)
            counts=db[3]
            alpha={w:counts[w]for w in set(' '.join(z['eva']for z in Z).split())}
            b={d['id']:counts[d['left']]for d in B}
            ranks={d['id']:1+sum(cnt>counts[d['left']] for cnt in counts.values()) for d in B if counts[d['left']]}
            out[name][mode]=dict(controls=refs,groups=groups,primary=primary,
               nonprimary_hits=[a for a in ans if (a['view']!='fwd'or a['column']!='eva')and (a['book'] or a['wild_face'] or a['wide_face'])],
               B_counts=b, B_minrank=ranks, letters=sum(len(w)*cnt for w,cnt in counts.items()),words=sum(counts.values()),types=len(counts),
               C_type_stats=dict(types=len(alpha),present=sum(v>0 for v in alpha.values()),all_unique_frequencies=sorted(alpha.values())),
               prevalence_B=dict(matched=sum(v>0 for v in b.values()),top100=sum(v<=100 for v in ranks.values()),
                  present_multichar=sum(len(d['left'])>1 and b[d['id']]>0 for d in B)))
            print(name,mode,meta['literal_panel'],{k:v for k,v in groups['eva'].items() if v}, 'all', {k:v for k,v in groups['any'].items()if v and k not in {'individual_face','individual_book','slots_face','slots_book'}})
            print('controls',[[r[k]for k in ['n','locus','panel','face','negative_face']]for r in refs.values()],out[name][mode]['prevalence_B'],len(alpha),sum(bool(v)for v in alpha.values()))
    Path('trace.json').write_text(dump(out),encoding='utf8')
if __name__=='__main__':main()

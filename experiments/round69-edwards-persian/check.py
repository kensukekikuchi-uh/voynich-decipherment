from argparse import ArgumentParser
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
import hashlib,json,re,sqlite3,unicodedata

D=Path(__file__).resolve().parent
IVT=re.compile(r'^<((?:f\d+[rv]\d*|fRos))\.(\d+),.([^>]+)>\s*(.*)$')
HDR=re.compile(r'^<(f\d+[rv]\d*|fRos)>\s*(?:<!([^>]*)>)?')
OPAQUE=re.compile(r'@\d{3};|&[A-Za-z0-9]+;?|\[[^\]]*\]|\{[^}]*\}')
BARRIER=re.compile(r'<[-~]>')
PROMPTS={
    'GC':('4oh','ae','4ohae'),
    'IT':('qok','al','qokal'),
    'ZL':('qok','al','qokal'),
    'RF':('qok','al','qokal'),
}
FILES={'GC':'calendar/GC2a-n.txt','IT':'calendar/IT2a-n.txt','ZL':'ZL3b-n.txt','RF':'calendar/RF1b-e.txt'}

@dataclass(frozen=True)
class Row:
    face:str
    no:int
    typ:str
    text:str
    register:str
    @property
    def folio(self):
        m=re.match('f([0-9]+)',self.face)
        return int(m[1]) if m else 1000
    @property
    def key(self):return f'{self.face}.{self.no}'

def read(text):
    curr=None;sect='?'
    for ln in text.splitlines():
        if m:=HDR.match(ln):
            curr=m[1]
            f=re.search(r'\$I=([A-Za-z])',m[2] or '')
            sect=f[1] if f else '?'
        elif m:=IVT.match(ln):
            f,i,t,s=m.groups()
            assert f==curr,(f,curr)
            yield Row(f,int(i),t,s,sect)
        elif ln.startswith(('f','<f','/')):raise ValueError(ln)

def parts(raw,mode):
    for p in BARRIER.split(raw):
        # isolate marked glyph alternatives inside a word; do not search through them
        p=re.sub('<[^>]*>','',p)
        p=OPAQUE.sub('?',p)
        if mode=='split':p=p.replace(',','.')
        elif mode=='join':p=p.replace(',','')
        elif mode!='strict':raise ValueError(mode)
        yield [x for x in p.split('.') if x]

def candidates(rows,run,mode):
    s,e,j=run; c=Counter(); given=[];contrast=[];bytyped=Counter(); types=Counter();foo=Counter()
    for r in rows:
        for a in parts(r.text,mode):
            c['positions']+=len(a)
            c['readable']+=sum(bool(re.fullmatch('[A-Za-z0-9]+',x)) for x in a)
            for i,w in enumerate(a):
                nxt=a[i+1] if i+1<len(a)else None
                q={'locus':r.key,'locus_type':r.typ,'ordinal_in_fragment':i+1}
                if w==j:
                    c['joined']+=1;given.append(dict(q,pattern='joined'))
                if w==s and nxt==e:
                    c['split_pair']+=1;given.append(dict(q,pattern='split_pair'))
                if w==e and nxt==s:
                    c['reverse_pair']+=1; contrast.append(q)
                if w==s:
                    c['prefix_word']+=1
                    c['prefix_next_opportunities']+=int(nxt is not None)
                    if nxt is not None:
                        foo[nxt]+=1
                if w==e:c['rhs_word']+=1
                if w.startswith(s):
                    c['starts_lhs_all']+=1
                    if w.startswith(j):
                        c['starts_joined']+=1
                    if w!=s:types[w[len(s):]]+=1
                if j in w:c['contains_joined']+=1
    for k in ('joined','split_pair','reverse_pair','prefix_word','prefix_next_opportunities','rhs_word','starts_lhs_all','starts_joined','contains_joined'):
        c[k]+=0
    for q in given:bytyped[q['locus_type']+'.'+q['pattern']]+=1
    return dict(summary=c,earliest_joined=next((x for x in given if x['pattern']=='joined'),None),
         earliest_split=next((x for x in given if x['pattern']=='split_pair'),None),
         latest_split=next((x for x in reversed(given) if x['pattern']=='split_pair'),None),
         first_reverse=next(iter(contrast),None),tables=bytyped,head_next_tokens=foo.most_common(8),head_in_word_suffix=types.most_common(8),
         first_after_f80={x:next((a for a in given if a['pattern']==x and int(re.match('f([0-9]+)',a['locus'])[1])>80),None)for x in ('joined','split_pair')})

def V(path):
    res={}
    for name,loc in FILES.items():
        inp=path/loc
        rows=list(read(inp.read_text()))
        scopes={'all_P0':[a for a in rows if a.typ=='P0'],
                'early_1_57_P0':[a for a in rows if a.typ=='P0' and a.folio<=57],
                'water_75_84_excluding_80_P0':[a for a in rows if a.typ=='P0' and 75<=a.folio<=84 and a.folio!=80],
                'outside_1_57_and_75_84_P0':[a for a in rows if a.typ=='P0' and a.folio>57 and not 75<=a.folio<=84],
                'other_registers':[a for a in rows if a.typ!='P0'],'f80v_only':[a for a in rows if a.typ=='P0' and a.face=='f80v']}
        forms={sc:{mode:candidates(a,PROMPTS[name],mode)for mode in ('strict','split','join')}
               for sc,a in scopes.items()}
        refs={}
        for f,i in [('f80v',22),('f80v',21),('f81r',21),('f95v1',5),('f107r',30)]:
            r=next((a for a in rows if a.face==f and a.no==i),None)
            if not r:continue
            refs[r.key]={'raw_without_comments':re.sub('<[^>]*>','',r.text),
                         'P0_ordinal':1+sum(a.face==f and a.typ=='P0' and a.no<i for a in rows),
                         'same_row_comma_splitting':list(parts(r.text,'split'))}
        res[name]=dict(inputhash=hashlib.sha256(inp.read_bytes()).hexdigest(),form=PROMPTS[name],forms=forms,primary=refs)
    return res

def normalized(w):
    # Keep each hemistich separate. ZWNJ is the only editorial joiner treated as boundary.
    w=unicodedata.normalize('NFC',w).translate(str.maketrans({'\u200c':' ', '\u200d':'','\u0640':'','ي':'ی','ى':'ی','ك':'ک'}))
    w=''.join(ch for ch in w if not unicodedata.combining(ch))
    return re.findall(r'[\u0621-\u063a\u0641-\u064aگپچژکۀی]+',w)

def unitlabels(v):
    return tuple(zip(v,v[1:]))

def cor(sdb):
    # SQLite stored as a passive data source; immutable, read-only, no extension loading.
    db=sqlite3.connect(sdb.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
    poets=db.execute("SELECT id,name,cat_id FROM poet").fetchall()
    assert len(poets)==1 and 'جامی' in poets[0][1]
    root=poets[0][2]
    cats={i:(p,t,u)for i,p,t,u in db.execute("SELECT id,parent_id,text,url FROM cat")}
    picked={}
    locks={'vaseta-eghd','fateha-shabab','khatema-hayat'}
    for i,(par,t,u) in cats.items():
        ladder=[u]
        cp=par
        while cp in cats and cp!=root:
            cp0,_,uu=cats[cp]
            ladder+=[uu];cp=cp0
        s='/'.join(ladder)
        for k in locks:
            if re.search(r'(^|/)'+k+'(/|$)',s) and any('/ghazal-' in x for x in ladder):
                picked[i]=k
                break
    if not picked:
        for i,(p,t,u) in cats.items():
            group={'غزلیات':p}
            if t!='غزلیات' or p not in cats:continue
            name=cats[p][1]
            for fa,sl in [('فاتحة الشباب','fateha-shabab'),('واسطه العقد','vaseta-eghd'),('خاتمة الحیات','khatema-hayat')]:
                if fa in name:picked[i]=sl
    mode='three-divan-ghazal-categories'
    if set(picked.values())!=locks:
        # Bounded official 2017 archive: category IDs read before inspecting verse text.
        assert cats[286][0]==root and all(cats[x][0]==286 for x in range(287,294))
        assert cats[1893][0]==286
        mode='haft-awrang-only-2017'
        picked={}
        locks={f'haft-{i-286}' for i in range(287,294)}
        for i in cats:
            x=i
            while x in cats and x not in (root,286,1893):
                if 287<=x<=293:
                    picked[i]=f'haft-{x-286}'
                    break
                x=cats[x][0]
    assert set(picked.values())==locks
    pool={t:[]for t in locks}
    refs={t:Counter()for t in locks}
    out=[]
    for pid,cid,url,orderno,position,txt in db.execute(
       "SELECT p.id,p.cat_id,p.url,v.vorder,v.position,v.text FROM poem p JOIN verse v on v.poem_id=p.id ORDER BY p.id,v.vorder"):
        if cid not in picked or position not in (0,1):continue
        name=picked[cid]
        tokens=normalized(txt)
        pairs=unitlabels(tokens)
        data={'poem':pid,'url':url,'verse':orderno,'position':position,'given':txt}
        out.append((pid,orderno,data))
        a=refs[name];a['hemistichs']+=1;a['tokens']+=len(tokens)
        a['split']+=pairs.count(('بی','تو'));a['reverse']+=pairs.count(('تو','بی'))
        a['joined']+=tokens.count('بیتو')
        if ('بی','تو') in pairs:
            h=hashlib.sha256(f'{pid}:{orderno}'.encode()).hexdigest()
            pool[name].append((h,pid,orderno,data))
    allrows={(pid,v):d for pid,v,d in out}
    assert len(allrows)==len(out)
    sample=[]
    seen=Counter()
    for h,pid,k,z,n in sorted((*q,n)for n,qs in pool.items()for q in qs):
        if seen[n]==4:continue
        if len(sample)==12:break
        companion=allrows.get((pid,k+(1 if z['position']==0 else -1)))
        if companion and companion['position']==z['position']:companion=None
        sample.append({'book':n,'selection':h,'row':z,'companion':companion})
        seen[n]+=1
    for c in refs.values():
        c['split']+=0;c['reverse']+=0;c['joined']+=0
    return {'scope':mode,'books':refs,'matches':{n:len(pool[n])for n in sorted(locks)},'sample':sample}

if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('root',type=Path)
    p.add_argument('--jami',type=Path)
    p.add_argument('--corpus-only',action='store_true')
    p.add_argument('--hash-corpus-context',action='store_true',
                   help='Keep IDs and hashes, not local copies of the classical verse text.')
    a=p.parse_args()
    d={} if a.corpus_only else {'voynich':V(a.root)}
    if a.jami:
        j=cor(a.jami)
        if a.hash_corpus_context:
            for q in j['sample']:
                for k in ('row','companion'):
                    if q[k]:
                        t=q[k].pop('given')
                        q[k]['text_sha256']=hashlib.sha256(t.encode()).hexdigest()
        d['jami']={'input_hash':hashlib.sha256(a.jami.read_bytes()).hexdigest(),'output':j}
    print(json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True))

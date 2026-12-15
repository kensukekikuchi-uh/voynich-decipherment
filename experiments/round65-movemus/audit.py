"""R65 • 2024 key only. Compare title-level positions, not independent translations."""
import os,re,hashlib,json,gzip,unicodedata
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
inputs=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
assert digest(Path('PLAN.md').read_bytes())=='6a276124ca53fad469020cc1fe5e04763877794bd0a904f1d8fc0d2d300b8012'
def get(k):
    b=(inputs/k).read_bytes()
    assert digest(b)==src[k]['sha256'],k
    return b
def rows(k):
    return get(k).decode('latin1').splitlines()
def mac(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
def norm(s):
    return mac(s).replace('h','').replace('j','i')
g='[aeio]*'
def records(lines):
    for lnum,l in enumerate(lines,1):
        tags=l[76:100].split()
        if not tags or tags[0] not in ('N','ADJ','V'):continue
        stems=[l[i:i+19].strip().lower() for i in range(0,76,19)]
        yield lnum,stems,tags
def endings(lines):
    val=[]
    for n,l in enumerate(lines,1):
        k=l.split('--')[0].split()
        if not k or k[0] not in ('N','V','ADJ'):continue
        p={'N':6,'ADJ':7,'V':8}[k[0]]
        e=k[p+2] if int(k[p+1]) else ''
        if len(e)!=int(k[p+1]):
            # Nov 2016 non-target entry, N 2 7 GEN, length 2 conflicting with 'yos'.
            assert n==242 and k[:3]==['N','2','7'] and e=='yos'
            continue
        val.append((n,k[:p],int(k[p]),e.lower()))
    return val
def declension(tags,ending):
    pos,a,b,g=tags[:4]
    if ending[0]!=pos or ending[1] not in ('0',a) or ending[2] not in ('0',b):return False
    if pos=='N':return ending[5] in (g,'X') or (ending[5]=='C' and g!='N')
    if pos=='ADJ':return g=='X' or ending[6] in (g,'X')
    return True

assert digest(Path('ends.json').read_bytes())=='bcf9368252ce09d49d9a161b91e82a4951c116330963a6e38d5579922ac993dd'
for k,v in src.items():
    if 'sha256' in v:get(k)
# unaccented forms for comparison; limited critical transcriptions, not article data.
# site key, article text, broad EVA equivalent, Latin, IVTFF key, Stolfi key, suffix slots from right/left
slots=[
('f16r',12,'@tly','otly','inanimus','f16r.2','f16r.P1.2',1),
('f16r',56,'daly','daly','halamus','f16r.10','f16r.P2.10',1),
('f37r',34,'@toly','otoly','ammovemus','f37r.5','f37r.P.5',-1),
('f42r',6,'eseoly','sholy','permovemus','f42r.16','f42r.P3.16',-1),
('f84r',4,'loly','loly','movemus','f84r.5','f84r.X.5',0),
('f84r',10,'@toly','otoly','ammovemus','f84r.11','f84r.X.11',0)]
pairs=['tardum ammovemus','vomitorius permovemus','editellus movemus','diviniformis ammovemus',
       'membrura halamus','halamus aliam','alamus aliam','contristatorius inanimus',
       'nos ita movemus corpus','ut alamus nostrum']
def paper():
    blocks=json.loads(Path('ends.json').read_text())
    keep={f:b for f,b in blocks.items() if b['lengths'][0]==b['lengths'][1]}
    def ix(entries):
        return {(f,i) for f,b in keep.items() for k in entries.split() for i in b[k]}
    n=sum(b['lengths'][0] for b in keep.values())
    ly=ix('ly')
    assert ly=={(f,i) for f,i,*_ in slots}
    def conf(y):
        return dict(both=len(ly&y),only_ly=len(ly-y),only_latin=len(y-ly),neither=n-len(ly|y),other_latin_sites=sorted(y-ly))
    assert slots[1][2]=='daly'
    return dict(n=n,excluded={f:b['lengths'] for f,b in blocks.items() if f not in keep},
                mus=conf(ix('mus')),mus_mis=conf(ix('mus mis')),mn=conf(ix('mus mis nus nis')),
                primary=[bool(re.fullmatch('d(a|an)?ly',slots[1][2])), 'd' in 'dal', 'dal'.endswith(('z','m'))])
def pages():
    out={}
    st=defaultdict(dict)
    def run(k,book,is_st):
        examples=[];n=0; hits=defaultdict(list)
        def split(s):return re.split('[.,|]',s.strip('.,| '))
        for key,txt in book.items():
            row=re.split(r'([.,|])',txt.strip('.,| '))
            n+=sum(bool(w) for w in row[0::2])
            for j,w in enumerate(row[0::2]):
                i=j*2
                if w in ('dalydal','daldaly'):hits[w].append([key,j+1])
                if w in ('daly','dal') and i+2<len(row) and row[i+1] in '.,' and row[i+2]==('daly' if w=='dal' else 'dal'):
                    hits[''.join(row[i:i+3])].append([key,j+1])
        for f,i,c,t,l,iv,sh,ind in slots:
            key=sh if is_st else iv
            if key not in book:continue
            s=book[key].strip('.,| ')
            z=split(s); a=z[ind]
            if f=='f16r' and i==56:
                # distinguish the segmentation from isolated agreement on two forms
                s=s.split('.')[1]
                a=s
            if f=='f84r':
                loc=key[:key.rindex('.')+1]+str(int(key[key.rindex('.')+1:])-1)
                prev=book.get(loc)
            elif ind==-1:prev=z[-2]
            else:prev=z[0]
            examples.append([f,i,key,prev,a,a==t])
        contrast={}
        for loc in (['f77v.P.13','f77v.P.24'] if is_st else ['f77v.18','f77v.29']):
            if loc not in book:continue
            if loc.endswith(('.13','.18')):
                contrast[loc]=split(book[loc])[-2:]
            else:
                contrast[loc]=re.findall(r'(?:^|[,.])([a-z]+[.,]daly[.,]dal[.,][a-z]+)(?:[.,]|$)',book[loc])
        out[k]={'rows':len(book),'nonempty_fields':n,'slots':examples,'f77v':contrast,'whole_rows_exact':dict(hits)}
    for k,v in src.items():
        if v['kind']!='ivtff':continue
        b={}
        for row in rows(k):
            m=re.match(r'<(f\d+[rv]\d*\.\d+),.[A-Za-z0-9]+>\s*(.*)',row)
            if not m:continue
            loc,t=m.groups()
            assert loc not in b
            b[loc]=re.sub(r'<(?:[%$]|![^>]*)>','',t).replace('<->','|')
        run(k,b,False)
    for row in gzip.decompress(get('text16e6.evt.gz')).decode('latin1').splitlines():
        m=re.match(r'<(f[0-9]+[rv]\d*\.[A-Za-z0-9]+\.\d+);(.)>\s+(\S.*)',row)
        if m:
            loc,ed,t=m.groups()
            t=re.sub('[!%]','',t).rstrip('-=')
            t=re.sub(r'-?\{(?:plant|crease|figure)[^}]*\}','|',t)
            t=re.sub(r'\{[^}]*\}','',t)
            assert loc not in st[ed]
            st[ed][loc]=t
    for ed,b in sorted(st.items()):run('Stolfi-'+ed,b,True)
    return out


# A compatibility envelope, not a deterministic inverse. Explicit gaps exclude independent
# u/y because Table 1 generally assigns them to [U]. Dialect and quantities not decided.
M='(?:m|n|gn|mn|mm|nn)'
W='[vbuy]'
Y='(?:us|is)'
L='l{1,2}'
# gaps prohibit inserting a vowel after explicit a. y always abuts final M.
patterns={'daly':g+L+g+'a'+M+Y,
          'dal':g+L+g+'a'+M+g,
          'loly':g+M+g+W+g+M+Y,
          '@toly':g+M+g+M+g+W+g+M+Y,
          'eseoly':g+'[fp][aeio]+r{1,2}(?:'+M+')?'+g+W+g+M+Y,
          '@tly':g+M+g+M+g+M+Y}
rx={k:re.compile(v) for k,v in patterns.items()}
def fits(k,w):return bool(rx[k].fullmatch(norm(w)))
def lex(kd,ki):
    digs=list(records(rows(kd))); endings_all=endings(rows(ki))
    @lru_cache(None)
    def acceptable(tags):
        return [(n,e,idx,ending) for n,e,idx,ending in endings_all if declension(tags,e)]
    assert Counter(t[0] for n,s,t in digs)['V']>7000
    wanted={s for p in pairs for s in p.split()} | {'admovemus','amovemus','promovemus','oleamus','monemus','manemus'}
    targetforms=defaultdict(list); matches=defaultdict(lambda:defaultdict(list))
    found=Counter()
    for n,st,tag in digs:
        pos=tag[0]
        for ei,e,idx,ending in acceptable(tuple(tag[:4])):
            if not idx or idx>4 or st[idx-1] in ('-','zzz'):continue
            w=st[idx-1]+ending
            if not re.fullmatch('[a-z]+',w):continue
            rec=[n,ei,' '.join(e[3:]),tag[3]]
            if w in wanted:targetforms[w].append([pos]+rec)
            if pos=='V' and e[3]=='PRES' and e[4]=='ACTIVE' and e[5] in ('IND','SUB') and e[6:8]==['1','P']:
                found['verb_entries']+=1
                for k in rx:
                    if k!='dal' and fits(k,w):matches[k][w].append(rec)
            if pos in ('N','ADJ') and e[3:5]==['ACC','S']:
                found['nominal_entries']+=1
                if fits('dal',w):matches['dal'][w].append([pos]+rec)
    for f,i,k,_,l,*a in slots:
        assert l in matches[k] and any(rec[2]=='PRES ACTIVE IND 1 P' for rec in matches[k][l])
    assert 'aliam' in matches['dal']
    direct={k:sorted(w for w,records in bag.items() if any(rr[2]=='PRES ACTIVE IND 1 P' for rr in records)) for k,bag in matches.items() if k!='dal'}
    return {'indicative_only':direct,'regular_stems':Counter(t[0] for n,s,t in digs),'grammar_totals':found,'targets':dict(targetforms),
        'compatibility':{k:dict(v) for k,v in matches.items()},
        'surface_compatible':{k:[w for w in sorted(wanted) if fits(k,w)] for k in rx}}

def uv(s):return mac(s).replace("v","u")
def ud(ww):
    counts={};overall=Counter();keys=Counter(); act=[];allpairs=Counter()
    words={'halamus','alamus','oleamus','permovemus','promovemus','inanimus','admovemus','ammovemus','amovemus','movemus','aliam'}
    forms=defaultdict(list)
    for key,ff in ww['compatibility'].items():
        if key=='dal':continue
        for w in ff:forms[uv(w)].append([key,w])
    collisions=[]
    hits={uv(w):w for w in words}
    checks={uv(x):x for x in pairs}
    lasts={x.split()[-1] for x in checks}
    for k,v in src.items():
        if v['kind']!='UD':continue
        n=0;tail=[];sid=None;strict=Counter();fold=Counter();ws=[]
        for ln,row in enumerate(get(k).decode('utf-8').splitlines(),1):
            if not row:
                sid=None;tail=[];continue
            if row.startswith('# sent_id = '):sid=row[12:]
            r=row.split('\t')
            if len(r)!=10 or not r[0].isdigit():continue
            n+=1;w=mac(r[1]);q=uv(w)
            if w in words:strict[w]+=1
            if q in forms and r[3]=='VERB':
                collisions.append([k,ln,sid,r[0],r[1],r[2],r[5],forms[q]])
            if q in hits:
                fold[hits[q]]+=1
                if hits[q]!='aliam':
                    act.append([k,ln,sid,r[0],r[1],r[2],r[3],r[5]])
            tail=(tail+[q])[-4:]
            if q in lasts:
                for t in range(2,len(tail)+1):
                    phrase=' '.join(tail[-t:])
                    if phrase in checks:
                        ws.append([sid,r[0],checks[phrase]])
                        allpairs[checks[phrase]]+=1
        counts[k]={'words':n,'literal':strict,'uv':fold,'pair_hits':ws}
        overall.update(fold);keys.update(strict)
    return dict(files=counts,n=sum(x['words'] for x in counts.values()),
        literal={w:keys[w] for w in sorted(words)},uv={w:overall[w] for w in sorted(words)},attestations_excluding_aliam=act,
        other_present_first_plural_forms_tagged_VERB=collisions,
        same_sentence_uv_including_punctuation={k:allpairs[k] for k in pairs})
def geometry():
    labels='a5 a32 a8 a12 b10 b3 a34 c12 a3 bP4 a14 bP3 a11 b9 b7'.split()
    codes=['?0 01 01 01 ?? ?? 00 00 00 00 00 00 00 ?0 00'.split(),
           '00 0? 00 0? 00 0? 00 00 00 00 ?0 00 00 ?0 00'.split()]
    groups={'marked_at':[1,3,5,6,7,8,13,14,15],'q_context':[2,4,9,11,12],'unassigned':[10]}
    result={}
    for name,idx in groups.items():
        a=[i for i in idx if all('1' in r[i-1] for r in codes)]
        b=[i for i in idx if all('00'==r[i-1] for r in codes)]
        result[name]=dict(positive_both=a,negative_both=b,other=sorted(set(idx)-set(a+b)))
    return dict(votes=[[i+1,lab,codes[0][i],codes[1][i]] for i,lab in enumerate(labels)],groups=groups,outcome=result)
def ext():
    maps=[]
    for shelf,index in [('3226',99),('3868',162)]:
        manifest=json.loads(get(f'm65ter{shelf}.json'))
        canvas=manifest['sequences'][0]['canvases'][index]
        assert src[f'm65ter{shelf}_{index}.jpg']['url'].startswith(canvas['images'][0]['resource']['service']['@id']+'/')
        maps.append([shelf,canvas['label'],manifest['metadata'][-1]])
    assert get('m65hec.htm').splitlines()[946].startswith(b"ut alamu' nostrum.")
    b=json.loads(get('m65gbsb.json'))
    c=b['sequences'][0]['canvases'][617]
    assert src['m65gbsb618.jpg']['url'].startswith(c['images'][0]['resource']['service']['@id']+'/')
    assert 'Ioannis apostoli I (' in b['structures'][57]['label']
    maps.append(['bsb00004648',c['label'],b['structures'][57]['label'],b['metadata'][2]['value']])
    return maps
def main():
    w1=lex('m60hisDICTLINE.GEN','m60hisINFLECTS.LAT')
    w2=lex('m38whitaker.txt','m38inflect.txt')
    assert {k:sorted(x) for k,x in w1['compatibility'].items()}=={k:sorted(x) for k,x in w2['compatibility'].items()}
    res=dict(article=paper(),readings=pages(),geometry=geometry(),ext=ext(),
       WW2016=w1,WWlater=w2,UD=ud(w1))
    print(json.dumps(res,ensure_ascii=False,sort_keys=True,indent=2))
if __name__=='__main__':main()


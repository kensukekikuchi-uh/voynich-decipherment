#!/usr/bin/env python3
"""Known medieval mixed plaintext/cipher rubric vs. anonymous word-pattern screen.
No ISO/palaeographic meaning is assigned to the Latin-like EVA letters.
Python 3.10+, stdlib only. Run: python3 rubrics.py --fetch ; python3 rubrics.py
"""
from collections import defaultdict, Counter
from pathlib import Path
from math import comb
import itertools,json,hashlib,sys,os,re
from xml.etree import ElementTree as ET
from urllib.request import urlopen, Request
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
D.mkdir(exist_ok=True,parents=True)
IDS=["MS-ADD-04087","MS-ADD-09308","MS-DD-00005-00076","MS-EE-00001-00015","MS-GONVILLE-AND-CAIUS-00178-00211","MS-GONVILLE-AND-CAIUS-00451-A-00750","MS-SJC-B-00015","MS-TRINITY-COLLEGE-O-00008-00002"]
TRANS=['ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt','VT0e-n.txt']
IMAGES={"a4087-439.jpg":"https://images.lib.cam.ac.uk/iiif/MS-ADD-04087-000-00439.jp2/full/!1900,1900/0/default.jpg","a4087-441.jpg":"https://images.lib.cam.ac.uk/iiif/MS-ADD-04087-000-00441.jp2/full/!1900,1900/0/default.jpg","a4087-446.jpg":"https://images.lib.cam.ac.uk/iiif/MS-ADD-04087-000-00446.jp2/full/!1900,1900/0/default.jpg","a4087-469.jpg":"https://images.lib.cam.ac.uk/iiif/MS-ADD-04087-000-00469.jp2/full/!1900,1900/0/default.jpg","reg-438.jpg":"https://images.lib.cam.ac.uk/iiif/MS-ADD-04087-000-00438.jp2/full/!1900,1900/0/default.jpg","reg-441.jpg":"https://images.lib.cam.ac.uk/iiif/MS-ADD-04087-000-00441.jp2/888,4125,2800,340/!2100,2100/0/default.jpg","reg-446.jpg":"https://images.lib.cam.ac.uk/iiif/MS-ADD-04087-000-00446.jp2/975,1825,2470,245/!2000,2000/0/default.jpg","reg-469.jpg":"https://images.lib.cam.ac.uk/iiif/MS-ADD-04087-000-00469.jp2/810,2880,2950,502/!2250,2250/0/default.jpg"}
URLS={f+'.xml':'https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/'+f+'/' for f in IDS}
URLS.update({f:'https://www.voynich.nu/data/'+f for f in TRANS})
URLS.update(IMAGES)
def provenance():
    out={}
    for f,u in URLS.items():
        path=D/f
        if '--fetch' in sys.argv and not path.exists():
            print('fetch',f,flush=True)
            b=urlopen(Request(u,headers={'User-Agent':'Historical text comparison/1.0'}),timeout=90).read()
            if f.endswith('.jpg'):assert b[:2]==b'\xff\xd8'
            path.write_bytes(b)
        raw=path.read_bytes()
        out[f]=dict(url=u,n=len(raw),sha256=hashlib.sha256(raw).hexdigest())
    return out
def xml():
    r={}
    for idd in IDS:
        ms=ET.parse(D/(idd+'.xml')).find('.//{*}msDesc')
        for i,node in enumerate(ms.findall('.//{*}finalRubric')):
            name=idd+':'+node.find('{*}locus').get('from')
            assert name not in r
            r[name]=' '.join(''.join(node.itertext()).split()).split(' ',1)[1]
    assert len(r)==45
    return r
# Cipher words only. Nature (1928) 122, 564; no shorthand final -m, no j/i distinction.
# Confirmed by comparison with Friedman (1982), p.224; different witnesses/readings.
CRIB=list(zip('vcrdhsm mcnezdhsm rlicrh azdsn hlgznnc ozrht'.split(),
              'tercium mendacium rogeri bacun iohanne paris'.split()))
ODD=['214v','216r','218v','230r']
def keycheck(allr):
    key={}
    for c,p in CRIB:
        assert len(c)==len(p)
        for x,y in zip(c,p):assert key.setdefault(x,y)==y
    assert len(set(key.values()))==len(key)
    decode=lambda s:''.join(key.get(c,'?' if c.isalpha() else c) for c in s.lower())
    encode=lambda s:''.join(dict((v,k) for k,v in key.items()).get(c,'?') for c in s.lower())
    allrows={e:allr[IDS[0]+':'+e].lower().split() for e in ODD}
    selected={'214v':[(-4,'?'),(-2,'?')], '216r':[(1,'magnum'),(3,'primum'),(4,'mendacium'),(5,'rogeri'),(6,'bacun'),(7,'ad'),((8,9),'iohannem'),((10,11),'paris')],
              '218v':[(1,'maius'),(2,'mendacium')],
              '230r':[(1,'tercium'),(2,'mendacium'),(3,'rogeri'),(4,'bacun'),(7,'iohannem'),(9,'paris')]}
    storage={}
    for e,sel in selected.items():
        results=[]
        for i,y in sel:
            x=''.join(allrows[e][j] for j in i) if isinstance(i,tuple) else allrows[e][i]
            b=dict(word=x,raw_decode=decode(x))
            if y!='?':
                # Predicted witnesses are NOT plaintext known independently in full.
                z=encode(y)
                common=min(len(x),len(z))
                mismatch=lambda f:sum(f(a)!=f(b) for a,b in zip(x,z))+abs(len(x)-len(z))
                b.update(candidate=y,encoded=z,overlap=common,exact=x==z,
                         diffs_plus_final_loss=mismatch(lambda a:a),
                         diffs_after_n_u=mismatch(lambda a:'n' if a=='u' else a))
            results.append(b)
        storage[e]=results
    margins=['fix marix mocix vix ahra maria','valsch vbren so nim gaf mich o']
    return dict(key=key,source_pairs=CRIB,rows=storage,
        latin_letter_probe={v:decode(v) for v in margins},
        note='214v first/last not aligned to a known personal name. 216r, 218v candidates exploratory. n=u is a sensitivity check, not a new key.')
def clean(z):
    z=re.sub(r'\[.*?\]',' ',z.lower())
    z=re.sub(r'\br\[eceytes\]','receytes',z)
    return re.findall('[a-z]+',z.replace('v','u').replace('j','i'))
def signature(a):
    d={}
    return tuple(tuple(d.setdefault(c,len(d)) for c in x) for x in a)
def dictionary(allr):
    bs=defaultdict(set)
    tri=[]
    for name,z in allr.items():
        if name in (IDS[0]+':'+p for p in ODD):continue
        words=clean(z)
        if name.startswith(IDS[-1]+':'):
            tri.append((name.split(':')[-1],words[-1]))
        for n in [2,3,4]:
            v=words[-n:]
            if len(v)<n or sum(map(len,v))<8:continue
            bs[tuple(v)].add(name)
    for v in ['explicit','expliciunt','finis','tenet','amen']:bs[(v,)].add('control')
    store=defaultdict(list)
    for v in sorted(bs):store[signature(v)].append(' '.join(v))
    # The power check uses an arbitrary one-to-one relabeling, not a proposed Latin value.
    assert all(' '.join(v) in store[signature([[ord(c)*313+11 for c in w] for w in v])] for v in bs)
    return store,dict(n=len(bs),by_n=dict(Counter(len(v) for v in bs)),
       n_patterns=len(store),positive=len(bs),trinity=tri,
       tenet=sum(w=='tenet' for _,w in tri),
       sources={' '.join(v):sorted(bs[v]) for v in sorted(bs)})
def parse(f,split):
    out={}
    for line in (D/f).read_text(encoding='latin1').splitlines():
        m=re.match(r'^<(f(\d+)[rv])\.(\d+),[^>]+>\s*(.+)',line)
        if not m or not 103<=int(m[2])<=116:continue
        raw=m[4];x=re.sub(r'<[^>]*>','',raw.replace('<->','?'))
        x=re.sub(r'\[([^:\]]+):[^\]]+\]',r'\1',x)
        x=re.sub(r'@\d+;','?',x)
        x=x.replace('{','').replace('}','').replace("'",'').replace(',','.' if split else '')
        tokens=[t if re.fullmatch('[a-z]+',t) else '?' for t in x.split('.') if t]
        out[m[1]+'.'+m[3]]=(m[1],'<%>' in raw,'<$>' in raw,tokens)
    return out
def eva(w,kind):
    if kind>=3:
        for a,b in zip(['cth','ckh','cph','cfh'],'TKPF'):w=w.replace(a,b)
    if kind>=1:w=w.replace('ch','C').replace('sh','S')
    if kind>=2:w=w.replace('ee','E').replace('ii','I')
    return w
def check(A,kind,store):
    out=defaultdict(Counter);matches=[];tails=[];last=None;hist=[]
    for name,(p,begin,end,words) in A.items():
        if p!=last or begin:hist=[]
        last=p;hist+=words
        if name.startswith('f116v.'):label='marginal'
        elif name=='f116r.50':label='last'
        else:label='paragraph' if end else 'other'
        out[label]['locations']+=1
        if label in ['last','marginal']:tails.append((' '.join(words),' '.join(eva(w,kind) for w in words)))
        for n in range(1,5):
            v=tuple(eva(w,kind) for w in hist[-n:])
            if len(v)<n or '?' in v:continue
            out[label]['valid'+str(n)]+=1
            sig=signature(v)
            if sig in store:
                out[label]['match'+str(n)]+=1
                matches.append((name,label,' '.join(v),store[sig]))
        if end:hist=[]
    return dict(counts=out,hits=matches,tails=tails)
def conditional(rows,v):
    distr=[1.0];by={};obs=0
    for p in sorted(set(rec[0] for rec in rows)):
        # number of v among all valid line-final ngrams; paragraph-ending exposure per page
        r=[rec for rec in rows if rec[0]==p]
        N=len(r);K=sum(t==v for u,e,t in r);m=sum(e for u,e,t in r)
        k=sum(e and t==v for u,e,t in r);obs+=k
        by[p]=dict(lines=N,endings=m,candidate=K,candidate_at_end=k)
        pmf=[comb(K,j)*comb(N-K,m-j)/comb(N,m) for j in range(min(m,K)+1)]
        d=[0.0]*(len(pmf)+len(distr)-1)
        for i,a in enumerate(distr):
            for j,b in enumerate(pmf):d[i+j]+=a*b
        distr=d
    assert abs(sum(distr)-1)<1e-8
    return dict(n=len(rows),ending=sum(e for p,e,t in rows),matches=sum(t==v for _,_,t in rows),at_end=obs,
        null_mean=round(sum(i*a for i,a in enumerate(distr)),5),tail=round(sum(distr[obs:]),10),by_page=by)
def signature_trial(A,n):
    train={104,115,106,113,108,111}
    rows=[]
    for name,(p,begin,end,words) in A.items():
        if p=='f116v' or len(words)<n or '?' in words[-n:]:continue
        rows.append((p,end,tuple(words[-n:])))
    build=[x for x in rows if int(x[0][1:-1]) in train]
    test=[x for x in rows if int(x[0][1:-1]) not in train]
    c=Counter(v for p,e,v in build if e)
    d=Counter(v for p,e,v in build if not e)
    npage=Counter(v for p,v in set((p,t) for p,e,t in build if e))
    eligible=[v for v in c if npage[v]>=2 and sum(map(len,v))>=(4 if n==1 else 6)]
    order=sorted(eligible,key=lambda v:(-npage[v],-c[v],d[v],v))
    trial={'n_eligible':len(order),'order':[(v,npage[v],c[v],d[v]) for v in order[:15]],
           'train_pages':sorted(set(p for p,e,t in build)),'held_pages':sorted(set(p for p,e,t in test))}
    if order:
        w=order[0]
        trial.update(chosen=w,training=conditional(build,w),held=conditional(test,w))
    return trial
def main():
    r=xml();known=keycheck(r);store,dic=dictionary(r)
    print(known['key'])
    for folio,L in known['rows'].items():
        print(folio,'; '.join(v['word']+'='+v['raw_decode'] for v in L))
    print(dic['by_n'],dic['tenet'],dic['trinity'])
    exp={}
    for split in [False,True]:
        a=parse(TRANS[0],split)
        res={}
        cond=[signature_trial(a,n) for n in (1,2)]
        for v in cond:
            print('split?',split,'eligible',v['n_eligible'],'picked',v.get('chosen'),{k:w for k,w in v.get('held',{}).items() if k!='by_page'})
        for kind in range(4):
            t=check(a,kind,store)
            res[kind]=t
            print(kind, 'hits',Counter((q[1],len(q[2].split())) for q in t['hits']), 'target',[u for u in t['hits'] if u[1] in ['marginal','last']])
        other={}
        for f in TRANS[1:]:
            z={k:v for k,v in parse(f,split).items() if k=='f116r.50'}
            assert len(z)==1
            other[f]=[check(z,t,store) for t in range(4)]
        exp['split' if split else 'merge']=dict(discovery=cond,screen=res,other=other)
    return dict(known=known,dictionary=dic,experiments=exp)
if __name__=='__main__':
    rec=provenance()
    out=main()
    (H/'rubrics.json').write_text(json.dumps({'files':rec,**out},indent=2)+'\n')


#!/usr/bin/env python3
"""Retest a single known 9-unit cipher-word constraint against four IVTFF witnesses. Python 3.10+, stdlib."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import combinations
from urllib.request import urlopen,Request
import json,re,os,sys,hashlib
H=Path(__file__).resolve().parent
D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
TRANS=['ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt','VT0e-n.txt']
def fetch(name,url):
    D.mkdir(exist_ok=True,parents=True)
    p=D/name
    if not p.exists() and '--fetch' in sys.argv:
        raw=urlopen(Request(url,headers={'User-Agent':'Academic source comparison/1.0'}),timeout=150).read()
        if name.endswith('.jpg'):assert raw[:2]==b'\xff\xd8'
        if name.endswith('.pdf'):assert raw[:4]==b'%PDF'
        p.write_bytes(raw)
    x=p.read_bytes()
    return dict(url=url,n=len(x),sha256=hashlib.sha256(x).hexdigest())
def parse(f,split,mode='first'):
    out=[]
    for line in (D/f).read_text(encoding='latin1').splitlines():
        m=re.match(r'^<(f(\d+)[rv])\.(\d+),([^>]+)>\s*(.+)',line)
        if not m or not 103<=int(m[2])<=116 or m[1]=='f116v':continue
        raw=m[5]
        # IVTFF <->, interrupt of physical line by drawing, is not a weak join.
        x=re.sub(r'<[^>]*>','',raw.replace('<->','.'))
        x=re.sub(r'\[([^:\]]+):([^\]]+)\]',lambda m:'?' if mode=='reject' else m[1+(mode=='last')],x)
        x=re.sub(r'@\d+;','?',x)
        x=x.replace('{','').replace('}','').replace("'",'').replace(',','.' if split else '')
        tokens=[t if re.fullmatch('[a-z]+',t) else '?' for t in x.split('.') if t]
        out.append((m[1]+'.'+m[3],m[1],'<%>' in raw,'<$>' in raw,tokens))
    return out
def eva(w,kind):
    if kind>=3:
        for a,b in zip(['cth','ckh','cph','cfh'],'TKPF'):w=w.replace(a,b)
    if kind>=1:w=w.replace('ch','C').replace('sh','S')
    if kind>=2:w=w.replace('ee','E').replace('ii','I')
    return w
def shape(w):
    return len(w)==9 and len(set(w))==8 and w[0]==w[-1]
def scan(rows,kind):
    nlines=0;P=[];W=[];b=None
    for line,p,beg,end,words in rows:
        nlines+=1
        if beg:
            assert b is None
            b=(line,len(W))
        W += [(line,i+1,t,eva(t,kind)) for i,t in enumerate(words)]
        if end:
            assert b is not None
            P.append((b[0],line,W[b[1]:]))
            b=None
    assert b is None
    def desc(V):
        valid=[v for v in V if '?' not in v[-1]]
        nine=[v for v in valid if len(v[-1])==9]
        vocab=Counter(v[-1] for v in nine)
        eight=sum(len(set(v[-1]))==8 for v in nine)
        hits=[v for v in nine if shape(v[-1])]
        return dict(slots=len(V),unreadable=len(V)-len(valid),nine=len(nine),
           nine_types=len(vocab),nine_types_at_least_three=sum(n>=3 for n in vocab.values()),
           nine_with_eight_distinct=eight,
           nine_same_ends=sum(v[-1][0]==v[-1][-1] for v in nine),
           expected_if_scramble_positions=round(eight/36,5),matches=hits)
    result=desc(W)
    result.update(n_lines=nlines,n_paragraphs=len(P) or None)
    if P:
        assert sum(len(par[2]) for par in P)==len(W)
        result['last3']=[dict(first=u,last=v,all=desc(w),tail12=desc(w[-12:])) for u,v,w in P[-3:]]
        assert [e[0] for e in P[-3:]]==['f116r.18','f116r.31','f116r.46']
        for kind2 in ('all','tail12'):
            groups=[[v[-1] for v in (w if kind2=='all' else w[-12:]) if '?' not in v[-1]] for _,_,w in P]
            candidates=[set(z for z in g if shape(z)) for g in groups]
            anypattern=[];sameword=[];samepage=0;unrestricted9=[];unrestrictedall=Counter()
            for i in range(len(P)-2):
                samepage+=int(P[i][0].split('.')[0]==P[i+2][0].split('.')[0])
                a,b1,c=candidates[i:i+3]
                if a and b1 and c:anypattern.append([P[i][0],P[i+2][1]])
                if a&b1&c:sameword.append([P[i][0],P[i+2][1],sorted(a&b1&c)])
                r,s,t=groups[i:i+3];z=set(r)&set(s)&set(t)
                unrestrictedall.update(set(len(q) for q in z))
                for q in sorted(z):
                    if len(q)==9:unrestricted9.append([P[i][0],P[i+2][1],q])
            result[kind2+'_triplets']=dict(triples=len(P)-2,within_one_page=samepage,
                          each_has_some_shape=anypattern,all_have_same_word=sameword,
                          same_9_no_shape=unrestricted9,same_any_word_by_length=dict(sorted(unrestrictedall.items())))
    return result
def run():
    assert shape('mendacium') and shape('mcnezdhsm') and shape('mcuezdhsm') and shape('mouezdhsm')
    assert not any(map(shape,['mendaciiu','mendaciumu','mendaciu','mendaciim']))
    result={};sources={f:fetch(f,'https://www.voynich.nu/data/'+f) for f in TRANS}
    allhits=[];doubles=[]
    for f in TRANS:
        for mode in (['first','reject','last'] if f.startswith('ZL') else ['first']):
            for split in [True,False]:
                rows=parse(f,split,mode)
                for k in range(4):
                    key=f.split('.')[0]+'/'+mode+'/'+('split' if split else 'join')+'/'+str(k)
                    d=result[key]=scan(rows,k)
                    if d['matches']:allhits.append(key)
                    if d.get('all_triplets',{}).get('same_9_no_shape'):doubles.append(key)
    print('parameter cells',len(result),'any shape',allhits,'repeated 9 without shape',doubles)
    for k,d in result.items():
        if not k.startswith('ZL3b-n/first/') and '/first/split/0' not in k:continue
        print(k,*(d[v] for v in ['slots','unreadable','nine','nine_with_eight_distinct','nine_same_ends','n_paragraphs']),d['matches'][:3])
    payload=dict(sources=sources,record_fields=['line','slot from one','EVA','grouped'],results=result)
    (H/'word-test.json').write_text(json.dumps(payload,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':run()


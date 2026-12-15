#!/usr/bin/env python3
"""A held formula: transfer only congruence relations, not an alphabet. See sign-forecast.md. Python 3.10+."""
from word_test import TRANS,H,D,fetch,eva
import re,json,itertools
from collections import Counter,defaultdict
CASES={'nuirginenat':['f72v2'],'ntauronat':['f71v','f72r1'],'nlibranat':['f72v1']}
# Initial capital I is roman, not part of this crib. Each encrypted n and nat- is essential.
def pattern(s):
    table={}
    return tuple(table.setdefault(c,len(table)) for c in s)
def bij(p,s):
    return len(p)==len(s) and '?' not in s and pattern(p)==pattern(s)
def compatible(pairs):
    return bij(''.join(p for p,s in pairs),''.join(s for p,s in pairs))
def read(f,mode):
    result=[]
    for row in (D/f).read_text(encoding='latin1').splitlines():
        m=re.match(r'^<(f70v[12]|f71[rv]|f72[rv][123]|f73[rv])\.(\d+),([^>]+)>\s*(.+)',row)
        if not m:continue
        page,line,tag,x=m.groups()
        assert tag in ('@Cc','@Lz','&Lz')
        x=re.sub(r'<[^>]+>','',x.replace('<->','.'))
        x=re.sub(r'\[([^:\]]+):([^\]]+)\]',lambda m:'?' if mode=='reject' else m[1+(mode=='last')],x)
        x=re.sub(r'@\d+;','?',x)
        x=re.sub(r"[{}']","",x)
        x=re.sub('[^a-z.,]','?',x)
        result.append((page,line,tag,x))
    assert Counter(z[2] for z in result)=={'@Cc':36,'@Lz':29,'&Lz':270}
    return result
def windows(s,size,ring):
    N=len(s)
    if N<size:return
    if ring:s+=s[:size-1]
    for j in range(len(s)-size+1):
        w=s[j:j+size]
        if '?' not in w:yield j,w,j+size>N
def scan(rows,kind,reverse):
    out={};counts=Counter()
    for p,pages in CASES.items():
        truth=[];ctrl=[];size=len(p);types=Counter()
        for page,line,tag,x in rows:
            # Tokenize symbols before ignoring spaces; do not create ligatures across words.
            s=''.join(eva(w,kind) for w in re.split(r'[.,]',x))
            if reverse:s=s[::-1]
            for pos,w,wrap in windows(s,size,tag=='@Cc'):
                typ=('on' if page in pages else 'off')+('/ring' if tag=='@Cc' else '/label')
                types[typ]+=1
                if not bij(p,w):continue
                rec={'loc':page+'.'+line,'kind':tag,'first':pos+1,'wrap':wrap,'sequence':w}
                (truth if page in pages else ctrl).append(rec)
        out[p]={'windows':dict(sorted(types.items())),'on':truth,'off':ctrl}
    hits=[]
    for candidate in itertools.product(*(out[p]['on'] for p in CASES)):
        paired=[(p,b['sequence']) for p,b in zip(CASES,candidate)]
        if compatible(paired):hits.append(candidate)
    out['all_same_key']=hits
    return out
def run():
    assert len(CASES)==3 and len({pattern(x) for x in CASES})==3
    # Independent software check: arbitrary fixed permuted alphabet, ring rotation, unknown, mismatch.
    sub=dict(zip('abcdefghijklmnopqrstuvwxyz','qwertyuiopasdfghjklzxcvbnm'))
    sample=[(p,''.join(sub[c] for c in p)) for p in CASES]
    assert compatible(sample)
    assert not compatible([sample[0],(sample[1][0],sample[1][1].replace(sub['n'],'!'))])
    for p,w in sample:
        assert any(z==w and wrap for i,z,wrap in windows(w[1:]+w[:1],len(p),True))
        assert not any(bij(p,z) for i,z,wrap in windows(w[1:]+w[:1],len(p),False))
        assert not list(windows(w[1:]+'?',len(p),True))
    meta={f:fetch(f,'https://www.voynich.nu/data/'+f) for f in TRANS}
    data={}
    for f in TRANS:
        for mode in (['first','reject','last'] if f.startswith('ZL') else ['first']):
            rows=read(f,mode)
            for kind in range(4):
                for rev in [False,True]:
                    key=f.split('.')[0]+'/'+mode+'/'+str(kind)+'/'+('rev' if rev else 'fwd')
                    d=data[key]=scan(rows,kind,rev)
                    if key.endswith('/first/0/fwd'):print(key,[(p,d[p]['windows'],len(d[p]['on']),len(d[p]['off'])) for p in CASES])
    summary={p:{key:sum(bool(d[p][key]) for d in data.values()) for key in ['on','off']} for p in CASES}
    summary.update(cells=len(data),all_same_key=sum(bool(d['all_same_key']) for d in data.values()))
    print(summary)
    (H/'sign-test.json').write_text(json.dumps(dict(hypothetical_only=True,sources=meta,cases=CASES,summary=summary,results=data),indent=1)+'\n')
if __name__=='__main__':run()


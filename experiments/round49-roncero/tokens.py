"""No external code executed. P0 stacks in physical order, with explicit tags."""
from sources import *
from collections import Counter,defaultdict
from itertools import chain,product,combinations
from fractions import Fraction as Q
from functools import lru_cache
from dataclasses import dataclass
from statistics import median
allfaces=list(X)
equal=[f for f in X if f not in ('f103r','f108v')]
flags=['f105r','f113r','f114r','f114v','f115r']
clean7=[f for f in equal if f not in flags]
held=['f113r','f113v','f115r','f115v']
unflagged=['f113v','f115v']
assert len(equal)==12 and len(clean7)==7
def rows(f,v):
    ls=texts(v)[f]
    if v!='RF':return ls
    zs=texts('ZL')[f]
    assert [i for i,s,a in ls]==[i for i,s,a in zs]
    return [(i,s,a)for (i,s,_),(_,_,a)in zip(ls,zs)]
@lru_cache(None)
def texts(v):
    z=defaultdict(list)
    for line in trans[v].read_text(encoding='latin1').splitlines():
        m=re.fullmatch(r'<(f\d+[rv])\.(\d+),.P0>\s*(.*)',line)
        if not m:continue
        f,n,s=m.groups()
        if f not in X and f!='f106v':continue
        a='<%>'in s
        s=re.sub(r'<[-~]>','.',s)
        s=re.sub('<[^>]*>','',s).strip()
        assert not re.search(r'[\[{][^\]}]*[.,\s][^\]}]*[\]}]',s)
        z[f].append((int(n),s,a))
    return dict(z)
def blocks(s):return tuple(tuple(t for t in w.split(',') if t)for w in re.split(r'[.\s]+',s)if w.strip(','))
def options(b):
    if len(b)<2:return [b]
    return [p for r in options(b[1:])for p in ((b[0],)+r,(b[0]+r[0],)+r[1:])]
def words(s,join):
    return tuple(t for t in re.split(r'[.\s]+',s.replace(',',''if join else '.')) if t)
def pure(t):return bool(re.fullmatch(r'[a-z]+',t))
def prefix(L,seq):
    i=0
    for t in L:
        if t==seq[i]:
            i+=1
            if i==len(seq):return i
    return i
def exact(L,seq):
    return [i+1 for i in range(len(L)-len(seq)+1) if tuple(L[i:i+len(seq)])==tuple(seq)]
def pred(t):
    return {'A':t.endswith(('daiin','dain')),'A0':t in ('daiin','dain'),
        'A1':t=='daiin','B':t.startswith('qo'),'B0':t.startswith('qo')and len(t)>2}
codes=tuple(pred(''))
def direction(code):return 'H'if code.startswith('A')else 'S'
def summarize(rr,join):
    raw=tuple(chain.from_iterable(words(s,join)for i,s,a in rr))
    known=[t for t in raw if pure(t)]
    n=len(known); assert n
    toks={k:sum(pred(t)[k]for t in known)for k in codes}
    ok=any('ok'in xs for i,s,a in rr for b in blocks(s)for xs in options(b))
    unk=any(not pure(t)for i,s,a in rr for b in blocks(s)for xs in options(b)for t in xs)
    return dict(start=rr[0][0],stop=rr[-1][0],rawCount=len(raw),n=n,missing=len(raw)-n,counts=toks,
         connector={'slot3':raw[2:3]==('ok',),'slot4':raw[3:4]==('ok',),
         'ok':'ok'in known,'okPrefix':any(t.startswith('ok')for t in known),
         'substring':any('ok'in t for t in known),'canByComma':ok,'canUncertain':ok or unk,
         'pchol':'pchol'in known,'initialPchol':raw[0]=='pchol'})
@lru_cache(None)
def paragraphs(f,v,join):
    rr=rows(f,v)
    assert rr[0][2] and all(x[0]<y[0]for x,y in zip(rr,rr[1:]))
    starts=[i for i,t in enumerate(rr)if t[2]]
    if v=='ZL'and f in X:
        assert [i for i,s,a in rr if a]==[t[0]for t in heights[f]if t[4]]
    return [summarize(rr[i:j],join)for i,j in zip(starts,starts[1:]+[len(rr)])]
def key(v,join):return v+('/join' if join else '/split')
def cohorts():
    sets={}
    for f in X:
        a=[p['start']for p in paragraphs(f,'ZL',False)];b=[p['start']for p in paragraphs(f,'IT',False)]
        sets[f]=dict(stars=len(X[f]),ZL=a,IT=b,equalBoundaries=a==b)
    assert [f for f in equal if int(f[1:-1])>110 and sets[f]['equalBoundaries']]==held
    return sets
heights=json.loads(files['heights'].read_text())['lines']
starY=json.loads(files['margins'].read_text())

def candidate(data,seq):
    chars=''.join(data)
    return dict(contiguous=exact(data,seq),allPresent=set(seq)<=set(data),
           matchingPrefix=prefix(data,seq),gapless=''.join(seq)in chars,
           termCounts={w:data.count(w)for w in seq})
def anchor(f,v,j,seq):
    rr=rows(f,v)
    data=tuple(chain.from_iterable(words(s,j)for _,s,_ in rr))
    assert candidate(seq,seq)['contiguous']==[1]and not candidate(seq[::-1],seq)['contiguous']
    d=candidate(data,seq)
    d.update(n=len(data),exactWithinLine=[i for i,s,a in rr if exact(words(s,j),seq)])
    return d
def template(v,j):
    pp=paragraphs('f103r',v,j)
    assert len(pp)==18
    x={k:[i+1 for i,p in enumerate(pp) if p['connector'][k]] for k in pp[0]['connector']}
    r=rows('f106v',v)
    return dict(count=len(pp),support=x,outer12={k:sum(i<=6 or i>12 for i in t)for k,t in x.items()},
          f104rPchol=[i for i,s,a in rows('f104r',v)for t in words(s,j)if t=='pchol'],
          f106vMultipleOk=[i for i,s,a in r if words(s,j).count('ok')>=2],
          f106vMultipleEmbedded=[i for i,s,a in r if sum('ok'in t for t in words(s,j)if pure(t))>=2],
          f106vAnyOk=[i for i,s,a in r if 'ok'in words(s,j)])
def main():
    verify();seq,star=article()
    out=dict(cohorts=cohorts(),examples=seq,models=star)
    for v,j in product(trans,(False,True)):
        k=key(v,j)
        x=dict(anchors={f:anchor(f,v,j,q)for f,q in seq.items()},template=template(v,j),
               paragraphs={f:paragraphs(f,v,j)for f in X})
        out[k]=x
        print(k,[(f,d['termCounts'],d['matchingPrefix'])for f,d in x['anchors'].items()], x['template'])
    store('tokens.json',out)
if __name__=='__main__':main()

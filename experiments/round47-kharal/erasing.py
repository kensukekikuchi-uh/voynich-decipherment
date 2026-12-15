"""Post-hoc: all C-cut solutions vs an erasing letter-to-string homomorphism.
Works for every type, with no candidate dictionary, language or known meanings.
"""
from common import *
from spaceless import solve,text
from functools import lru_cache
from itertools import product
def failure(v,w):
    # Necessary independently for each native symbol. Sufficient for allowing
    # arbitrary rearrangement inside each word, as columns for different
    # output symbols can be concatenated in any fixed order.
    keys=sorted(set(''.join(v)))
    cols=sorted(set(tuple(s.count(k)for s in v)for k in keys))
    @lru_cache(None)
    def fits(t):
        if sum(t)==0:return True
        first=next(i for i,n in enumerate(t)if n)
        return any(fits(tuple(a-b for a,b in zip(t,x)))for x in cols
                   if x[first] and all(b<=a for a,b in zip(t,x)))
    for c in sorted(set(''.join(w))):
        t=tuple(s.count(c)for s in w)
        if not fits(t):return [c,t]
    return None
def exact(v,w):
    # Does not use incidence pruning. The shortest target words first only
    # changes recursion order. Same input letter means identical string,
    # including the legitimate empty string. Unknown letters try every prefix.
    permutation=sorted(range(len(w)),key=lambda i:len(w[i]))
    def rec(k,p,t,d):
        if k==len(w):return True
        i=permutation[k]
        if p==len(v[i]):
            return t==len(w[i]) and rec(k+1,0,0,d)
        c=v[i][p]
        if c in d:
            return w[i].startswith(d[c],t)and rec(k,p+1,t+len(d[c]),d)
        return any(rec(k,p+1,j,dict(d,**{c:w[i][t:j]}))for j in range(t,len(w[i])+1))
    return rec(0,0,0,{})
def check():
    toy=[(('abc','bc','a'),('xy','y','x'),True,True), # b or c empty
         (('abc','bc','a'),('xy','x','y'),False,True), # order contradiction
         (('aaa','a'),('xo','x'),False,False)]
    for v,w,y,z in toy:
        assert exact(v,w)==y and (failure(v,w)is None)==z
    alpha=['','u','v','uu','uv','vu','vv']
    trial=0
    for v in product(('a','b','ab','ba','aa','abb'),repeat=2):
        full=set();multi=set()
        for x,y in product(alpha,repeat=2):
            s=tuple(''.join(x if c=='a'else y for c in token)for token in v)
            full.add(s);multi.add(tuple(''.join(sorted(g))for g in s))
        for w in product(alpha,repeat=2):
            assert exact(v,w)==(w in full)
            assert (failure(v,w)is None)==(tuple(''.join(sorted(g))for g in w)in multi)
            trial+=1
    return trial
def main():
    verify();v=source()[:7];out={'toys':check(),'lenC':sum(map(len,v))}
    ab=json.loads(Path('spaceless.json').read_text())
    for k,r in ab.items():
        if not 'scores'in r:continue
        sourceStrings=text(*k.split('/'))
        rec,cuts=solve(*sourceStrings,1,True)
        assert len(cuts)==r['scores'][-1]['segmentations']
        assert max(t[-1]-t[0]for t in cuts)<out['lenC']
        c=sourceStrings[-1];audit=[]
        for cc in sorted(cuts):
            w=[c[i:j]for i,j in zip(cc,cc[1:])]
            f=failure(v,w);ok=exact(v,w)
            assert not ok or f is None
            audit.append([cc,w,f,ok])
        rep=dict(cuts=len(cuts),passIncidence=sum(x[2]is None for x in audit),passOrdered=sum(x[3]for x in audit))
        print(k,rep,flush=True)
        out[k]=dict(**rep,cutLog=audit)
    store('erasing.json',out)
if __name__=='__main__': main()

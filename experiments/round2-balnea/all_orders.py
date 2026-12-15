"""Exact feasibility over unknown partitions. No requirements on verse length or page order within a chapter."""
from collections import Counter,defaultdict
from itertools import permutations
from bisect import bisect_left
from pathlib import Path
import random,json
import bifolia as b
from headers import data
def fit(words,seq,proof=False):
    """Can repeated chapter heads each have a fixed marker at a strictly increasing subset of paragraph starts?
    Unknown marker 0 matches any. Distinct words may share the same value. Sequence offsets are zero-based.
    Keep earliest end-index for each live assignment. At an unassigned repeated symbol a wildcard now
    dominates every still later assignment, since the word may remain unassigned until a later occurrence.
    """
    n=len(seq);L=len(words)
    x=Counter(words)
    active={a:k for k,a in enumerate(x0 for x0 in x if x[x0]>1)}
    pos=defaultdict(list)
    for i,v in enumerate(seq):pos[v].append(i)
    if n<L:return None
    states={(0,)*len(active):(-1,())}
    for i,a in enumerate(words):
        k=active.get(a)
        x[a]-=1
        remaining=x[a]
        last=n-(L-i)
        new={}
        for assign,(prev,path) in states.items():
            val=0 if k is None else assign[k]
            if k is None:
                ops=[(prev+1,0)] if prev<last else []
            elif val:
                z=prev+1
                while z<=last and seq[z] not in (0,val):z+=1
                ops=[(z,val)] if z<=last else []
            elif not remaining:
                ops=[(prev+1,0)] if prev<last else []
            else:
                ops=[];seen=set()
                for z in range(prev+1,last+1):
                    v=seq[z]
                    if v in seen:continue
                    if not v:
                        ops.append((z,0));break
                    seen.add(v)
                    count=len(pos[0])-bisect_left(pos[0],z+1)+len(pos[v])-bisect_left(pos[v],z+1)
                    if count>=remaining:ops.append((z,v))
            for z,y in ops:
                xx=assign if k is None else assign[:k]+((y if remaining else 0),)+assign[k+1:]
                if xx not in new or new[xx][0]>z:
                    new[xx]=(z,path+(z,) if proof else ())
        states=new
        if not states:return None
    result=min(states.values())
    if proof:
        q=result[1]
        assert len(q)==L and all(i<j for i,j in zip(q,q[1:]))
        assert all(len({seq[i] for w,i in zip(words,q) if w==a and seq[i]})<=1 for a in x)
    return result
def verify():
    rng=random.Random(521379)
    yes=no=0
    for t in range(1600):
        W=[rng.randrange(1,6) for _ in range(rng.randrange(1,9))]
        S=[rng.randrange(0,8) for _ in range(rng.randrange(1,13))]
        expected=b.brute([[w] for w in W],[[1,v,0] for v in S],False)
        actual=fit(W,S,True) is not None
        assert expected==actual,(W,S,expected,actual)
        yes+=expected;no+=not expected
    return [yes,no]
def script():
    out={'test_cases':verify(),'tests':{}}
    R=data()
    for src in ('ZL','ZL_split','IT','VT','RF'):
      groups=b.P[src]
      folio={i:[t[1] for side in 'rv' for t in groups[f'f{i}{side}']] for i in range(75,85)}
      samples={}
      for name,numbers in b.orders.items():
        W=[R[num]['word'] for num in numbers]
        results={}
        for layout in ('sequential','nested'):
            kept=[];first=None
            for left in permutations(range(75,80)):
                fols=([f for i in left for f in (i,159-i)] if layout=='sequential'
                      else list(left)+[159-i for i in left[::-1]])
                seq=[m for f in fols for m in folio[f]]
                r=fit(W,seq,True)
                if r is not None:
                    kept.append(fols)
                    if first is None:first=dict(folios=fols,cuts=r[1])
            print(src,name,layout,len(kept),flush=True)
            results[layout]=dict(retained=len(kept),first=first,of=120)
        samples[name]=results
      out['tests'][src]=samples
    return out
if __name__=='__main__':
    Path('all_orders.json').write_text(json.dumps(script(),indent=2)+'\n')


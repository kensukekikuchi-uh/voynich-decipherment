from itertools import combinations, permutations
from bisect import bisect_left,bisect_right
from math import fsum,log
import json, hashlib
from pathlib import Path
import sys
b=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(b).hexdigest()=='a105ef486a4d7aec09ec3e745a60eadcc7f3377e6d52010f1d3c1ed83f299af2'
z=json.loads(b)
S=[[fsum((log(z['N']/f)**2 for f in e[3])) for e in row] for row in z['matrix']]
classes=z['classes']
def score(ids, same):
    a,b=ids[:len(ids)//2],ids[len(ids)//2:]
    observed=fsum(S[i][i] for i in ids)
    eps=1e-11*max(1,abs(observed))
    total=eq=ge=0
    mx=float('-inf')
    for A in combinations(ids,len(a)):
        B=tuple(j for j in ids if j not in A)
        if same:
            if sorted(classes[i] for i in a)!=sorted(classes[i] for i in A):continue
            if sorted(classes[i] for i in b)!=sorted(classes[i] for i in B):continue
        aa=sorted(fsum(S[i][j] for i,j in zip(a,P)) for P in permutations(A) if not same or all(classes[i]==classes[j] for i,j in zip(a,P)))
        bb=sorted(fsum(S[i][j] for i,j in zip(b,P)) for P in permutations(B) if not same or all(classes[i]==classes[j] for i,j in zip(b,P)))
        if not aa or not bb:continue
        mx=max(mx,aa[-1]+bb[-1]); total+=len(aa)*len(bb)
        for x in aa:
            p=bisect_left(bb,observed-eps-x)
            q=bisect_right(bb,observed+eps-x)
            ge+=len(bb)-p;eq+=q-p
    return dict(observed=observed,maximum=mx,n_allocations=total,at_least=ge,tied=eq,above=ge-eq)
all_=tuple(range(12));rest=tuple(i for i in all_ if i!=z['omit'])
for a,b in [(all_,False),(rest,False),(rest,True)]:
    print(json.dumps(score(a,b),sort_keys=True))

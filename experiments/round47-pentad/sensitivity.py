"""R47: independent exact cross-check when no equivalence r ~ @192 is assumed."""
from pathlib import Path
from collections import Counter
from math import prod,comb,perm,factorial
from fractions import Fraction
from functools import lru_cache
import json
raw=json.loads(Path('result.json').read_text())['ZL3b-n']['raw']
seq=''.join(dict(o='o',y='y',e='e').get(v,'L' if v=='@140;' else '_') for v in raw)
assert seq[1:6]=='o_yeL'
def count(s):
    return [i+1 for i in range(len(s)-4) if s[i]=='o' and s[i+2:i+5]=='yeL']
assert count(seq)==[2,10,17]
# Every copy consumes an o and L. Four non-free positions required.
# Proper overlaps would require o=y/e/L or y=e (shift by one).
pattern='o?yeL'
for i in range(1,5):
    assert any(a!=b and '?' not in (a,b) for a,b in zip(pattern,pattern[i:]))
s=seq[0]+seq[6:]
alphabet='oyeL_'
total=tuple(s.count(c) for c in alphabet)
assert sum(total)==21
assert min(total[:4])==2
analytical=Fraction(comb(20-4*2,2)*prod(perm(n,2) for n in total[:4]),perm(21,8))
# Entire distinct permutations, including the first free position before 1..5.
# State is a set of possible prefix lengths. Position 1 cannot cover an entire
# pentad. We ignore it while allowing it to consume any one of the five classes.
@lru_cache(None)
def exact(left,prefixes,hit):
    if not sum(left):return (int(hit==2),1)
    a=b=0
    for i,n in enumerate(left):
        if not n: continue
        c=alphabet[i]; nxt=tuple(k-(i==j) for j,k in enumerate(left))
        prefix=() if sum(left)==21 else tuple(j+1 for j in (0,)+prefixes if pattern[j] in ('?',c))
        found=int(len(pattern) in prefix)
        x,y=exact(nxt,tuple(p for p in prefix if p<len(pattern)),hit+found)
        a+=x;b+=y
    return a,b
fav,space=exact(total,(),0)
assert space==factorial(21)//prod(factorial(n) for n in total)
assert Fraction(fav,space)==analytical
print(json.dumps(dict(first_five_slots='fixed at 2:6 inclusive',accepted='o ANY y e @140;',alphabet=alphabet,
        counts=total,observed=count(seq),distinct_space=space,two_copies=fav,exact=str(analytical),
        p=float(analytical)),indent=1))

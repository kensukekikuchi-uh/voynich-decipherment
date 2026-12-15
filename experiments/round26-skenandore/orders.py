"""Exact multiset permutation evidence for an explicitly over-permissive reading.
Secondary diagnostic after Monte Carlo; no semantic text is proposed."""
from collections import Counter
from functools import lru_cache
from math import factorial,prod
from fractions import Fraction
from probe import iv,wordmatch,wm
import itertools,json
path='TPRAM'
def mask(seq):
 return [''.join(g for g in path if wordmatch(w,g,True))for k,i,w in seq]
def success(seq):
 j=0
 for r in seq:
  if path[j]in r:j+=1
  if j==len(path):return True
 return False
def evaluate(groups):
 kinds=tuple(sorted(k for k in groups if k));initial=tuple(groups[k]for k in kinds)
 def totals(c):return factorial(sum(c))//prod(factorial(n)for n in c)
 @lru_cache(None)
 def count(c,j):
  if j==len(path):return totals(c)
  if sum(c)<len(path)-j:return 0
  return sum(count(c[:i]+(n-1,)+c[i+1:],j+int(path[j]in kinds[i]))for i,n in enumerate(c)if n)
 return count(initial,0),totals(initial)
for sample in (('TR','PR','R','RAM','M'),('TR','PR','R','RAM','M','M','','RAM'),('TR','PR','RAM','M','TR','PR','M')):
 a,b=evaluate(Counter(sample));p=list(set(itertools.permutations([w for w in sample if w])))
 assert len(p)==b and a==sum(map(success,p))
def one(t):
 seq=iv.words(iv.sample(t)['f31r']);roles=mask(seq);position=next(j for j,(l,i,w)in enumerate(seq)if l=='f31r.13'and i==3)
 assert seq[position][2]in ('okedy','otedy')
 switched=seq[:];switched[position]=(seq[position][0],3,'okedy'if seq[position][2]=='otedy'else 'otedy')
 base=success(roles);alternate=success(mask(switched))
 assert base==(len(wm(seq,path,True))==5) and base!=alternate
 a,b=evaluate(Counter(roles))
 return {'original':seq[position][2],'complete_in_order_wide':base,'alternate_only_at_target':alternate,
         'masks':dict(Counter(roles)),'complete_orders':a,'possible_orders':b,'ratio':str(Fraction(a,b)),'probability':a/b}
print(json.dumps({ed:one(ed)for ed in iv.files},indent=1))

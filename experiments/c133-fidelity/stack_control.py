"""Logical controls for stack-withholding; entirely synthetic, no external data."""
from itertools import product
from functools import lru_cache
from pathlib import Path
import json
assert __debug__
def parser(nonrec,recursive,drop=(),ban=()):
 # artificial atoms for these examples only; composites first
 atoms=['qo','q','k','d']
 def split(s):
  out=[]
  while s:
   p=next(v for v in atoms if s.startswith(v))
   out.append(p);s=s[len(p):]
  return out
 stack={};atom=set()
 for t in sorted(set(recursive)-set(drop)):
  for i in range(1,len(t)):
   p,b=t[:i],t[i:]
   if b not in nonrec:continue
   stack[t]=(p,b)
   atom.update((x,b)for x in split(p));break
 supported={v for p,v in stack.values()}
 prefixes=sorted({p for p,v in stack.values()},key=lambda p:(-len(p),p))
 @lru_cache(None)
 def go(t):
  if t in nonrec:
   r=stack[t][1]if t in stack else t if t in supported else None
   return ['exact',r]
  if t not in ban:
   for p in prefixes:
    if t.startswith(p)and len(t)>len(p):
     _,r=go(t[len(p):])
     if r and stack.get(p+r)==(p,r):return ['stack',r]
   for a in atoms:
    if t.startswith(a)and len(t)>len(a):
     _,r=go(t[len(a):])
     if (a,r)in atom:return ['atom',r]
  return ['fail',None]
 return go
def verify():
 E=['zz'];a='kzz';A=[a];B=A+['dzz']
 her=parser(E,A)
 cut=parser(E,A,A)
 others=parser(E,B,A)
 mixed=['kqozz','qodzz','qkozz']
 f=parser(['zz','ozz'],mixed,mixed[:1])
 g=parser(['zz','ozz'],mixed,mixed[:2])
 overlap=parser(['zz',a],A)
 no=parser(['zz',a],A,A)
 assert f('qozz')==['atom','zz']and f('kqozz')==['fail',None]
 assert g('qozz')==g('kqozz')==['atom','ozz']
 assert her(a)==['stack','zz'] and cut(a)==others(a)==['fail',None]
 assert overlap(a)==['exact','zz']and no(a)==['exact',None]
 # With one root, no barriers and unit atoms d,k, the outcome is exactly
 # alphabet containment, except the empty prefix is never queried here.
 strings=lambda lo,hi:[''.join(x)for r in range(lo,hi+1)for x in product('dk',repeat=r)]
 base=strings(1,2);test=strings(1,4)
 good=count=0
 for bits in product(range(2),repeat=len(base)):
  stems=[p for p,x in zip(base,bits)if x]
  alphabet=set(''.join(stems))
  fn=parser(E,[p+'zz'for p in stems])
  for v in test:
   ok=fn(v+'zz')[0]!='fail'
   assert ok==(set(v)<=alphabet)
   count+=1;good+=ok
 assert (count,good)==(1920,1734)
 return {'exhaustive':[count,good],'self_then_removed':[her(a),cut(a)],'support_without_atom':[others('zz'),others(a)],'recursive_exact_overlap':[overlap(a),no(a)],'ordered_roots_and_nonmonotonicity':[True,f('ozz'),f('qozz'),f('kqozz'),g('qozz'),g('kqozz')]}
if __name__=='__main__':
 assert verify()==json.loads(Path(__file__).with_name('expected.json').read_bytes())
 print('Synthetic checks passed. No manuscript input was used.')

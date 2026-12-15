"""Exact anagram reachability for all-distinct-letter targets. No lexical oracle."""
import collections, itertools, hashlib, math, random, json, os, sys, re
from collections import Counter,defaultdict
from functools import lru_cache
def sig(word):return ''.join(sorted(word))
def unique(word):return len(set(word))==len(word)
def support(word):return set(word.replace('?',''))
@lru_cache(100000)
def signature(words):
 # Groups letters by which of the selected words contain them.
 A=defaultdict(list)
 for c in sorted(set(''.join(words))):
  A[sum(1<<j for j,w in enumerate(words) if c in w)].append(c)
 return {m:''.join(v)for m,v in A.items()}
def profile(words):return {m:len(v)for m,v in signature(words).items()}
def solutions(X,Y):
 A=signature(X);B=signature(Y)
 assert profile(X)==profile(Y)
 m=sorted(A)
 for values in itertools.product(*(itertools.permutations(B[i])for i in m)):
  yield dict(zip(''.join(A[i]for i in m),''.join(map(''.join,values))))
def normalize(L):
 assert all(unique(t)for t,_ in L)
 return [(t,tuple(sorted(s for s in opts if unique(s) and len(s)==len(t))))for t,opts in L]
def injection(L):
 # EXACT counting. Each item: target, ITERABLE of sorted distinct source bags.
 C=normalize(L)
 assert all('?'not in s for _,opts in C for s in opts)
 def go(i,X,Y):
  if i==len(C):
   yield X,Y
   return
  t,U=C[i]; T=Y+(t,);P=profile(T)
  for s in U:
   if any(len(set(s).intersection(u))!=len(set(t).intersection(v))for u,v in zip(X,Y)):continue
   Z=X+(s,)
   if profile(Z)==P:yield from go(i+1,Z,T)
 return go(0,(),())
def num_keys(T):return math.prod(math.factorial(n)for n in profile(tuple(T)).values())
def eligible(A,t,s,invert):
 # Fixed assignments and unassigned slots; ? is a fresh implicit unconstrained
 # input character, which may coincide with a known one not used in this word.
 p=set(t);q=''
 for c in s.replace('?',''):
  if c not in A:q+=c
  elif A[c]in p:p.remove(A[c])
  else:return
 if invert:p.difference_update(A.values())
 if len(p)>=len(q):return q,''.join(sorted(p))
def feasible(L,invert=False):
 # L = [(TARGET, {(candidate sorted bag): set(source positions)})]
 # One exact witness for complete words; independent ? and reading choices
 # lead only to an upper envelope on consistency if unresolved.
 calls=0
 assert all(unique(t)for t,_ in L)
 D=[(t,tuple(sorted((s for s in opt if len(s)==len(t)and unique(s.replace('?',''))),key=lambda u:(u.count('?'),u))))for t,opt in L]
 if any(not ys for t,ys in D):return None,0
 def rec(j,A,Q):
  nonlocal calls
  calls+=1
  if j==len(D):return list(Q),dict(sorted(A.items()))
  t,opts=D[j]
  for s in opts:
   if j>0 and t==D[j-1][0]and s<Q[-1]:continue
   if j>0 and t==D[j-1][0]and s==Q[-1]and len(L[j][1][s])<2:continue
   z=eligible(A,t,s,invert)
   if z is None:continue
   q,p=z
   for vs in itertools.permutations(p,len(q)):
    B=A|dict(zip(q,vs))
    if not all(any(eligible(B,y,v,invert) is not None for v in V)for y,V in D[j+1:]):continue
    ans=rec(j+1,B,Q+(s,))
    if ans is not None:return ans
  return None
 return rec(0,{},()),calls
def validate(L,certificate,invert):
 X,A=certificate;assert len(L)==len(X)
 assert not invert or len(set(A.values()))==len(A)
 assert set(A)==support(''.join(X))
 for j,((t,opts),s)in enumerate(zip(L,X)):
  assert s in opts
  assert len(s)==len(t)
  outs=[A[c]for c in s if c!='?']
  assert Counter(t)>=Counter(outs)
  if j and t==L[j-1][0]and s==X[j-1]:assert len(opts[s])>=2
def make_word(t,u):return ''.join(u[c]for c in t)
def counts(L):
 W=list(injection(L));T=[t for t,_ in L]
 # A *specified* injective mapping over the used signs makes each target
 # preimage unique. Distinct surviving bag tuples thus imply distinct keys.
 n=num_keys(T)
 x=list(W[0][0])if W else []
 return {'tuples':len(W),'keys_per':n,'keys':n*len(W),'example':x}
if __name__=='__main__':
 a=[('DICEBA',{'dekoqy':[1]}),('ACETO',{'acdey':[2],'adimp':[3]})];print(counts(a))


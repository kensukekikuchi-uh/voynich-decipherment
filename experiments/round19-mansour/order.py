"""Recoverability of the quotation's order under fixed code: labelled-edge proof and direct checks."""
import engine as E
import attest as T
from collections import Counter,defaultdict
from itertools import permutations,product
from math import factorial,prod
import json

def sig(e,kind):
 # Prefix marker is preserved for a given raw word; absolute row identity stronger than semantic gloss.
 s=[e['line'],e['prefix_qo']]
 if kind>=2:s.append(e['pass_']=='second')
 if kind>=3:s.append(e['shift'])
 return tuple(s)
def base(W):
 d=E.mode(W)
 return {w:E.event(w,E.clean(w)[0],d)for w in W}
def diffs(W,kind,b):
 return sum(sig(e,kind)!=sig(b[e['raw']],kind)for e in E.scan(W)['events'])
def memo(W,dialect):
 d=defaultdict(set)
 for w in set(W):
  d[w].add(E.clean(w)[0])
 return d

def pair_costs(W,kind):
 b=base(W);d=E.mode(W);H={};V=set()
 for i,w in enumerate(W):
  for j,v in enumerate(W):
   x,y=E.clean(w)[0],E.clean(v)[0]
   if not E.swap(x,y):continue
   assert i!=j
   a,c=E.shifted([x,y])
   cost=(sig(b[w],kind)!=sig(E.event(w,a,d),kind))+(sig(b[v],kind)!=sig(E.event(v,c,d),kind))
   V.add(j);H.setdefault(i,{})[j]=cost
 assert not V.intersection(H)
 return H
def census(W,kind):
 H=pair_costs(W,kind);Q=Counter({(0,0):1});n=len(W)
 # Expand each optional chosen nonconflicting edge contribution z^c-1.
 for i in sorted(H):
  R=Q.copy()
  for (mask,k),a in Q.items():
   for j,c in H[i].items():
    if (1<<j)&mask or c==0:continue
    m=mask|(1<<j)
    R[m,k+c]+=a;R[m,k]-=a
  Q=R
 masses=Counter()
 for (mask,k),a in Q.items():masses[k]+=a*factorial(n-mask.bit_count())
 assert sum(masses.values())==factorial(n)
 den=prod(factorial(v)for v in Counter(W).values())
 assert all(v>=0 and v%den==0 for v in masses.values())
 return {k:v//den for k,v in masses.items()if v}
def proof(W):
 raw=[];fixed=[]
 mode=E.mode(W)
 for w in W:
  y=E.clean(w)[0]
  if E.match(w,w,mode)[0]is not None:raw.append(w)
  else:
   # Stronger than needed: every arbitrary normalized neighbor is allowed.
   assert not E.swap('ar',y) and not E.swap(y,'aaa')
   row=E.match(w,y,mode)[0];assert row
   fixed.append(dict(w=w,y=y,row=row))
 return dict(mode=mode,raw=raw,protected_by_context=fixed)
def consecutive(W):
 return sum(E.swap(E.clean(u)[0],E.clean(v)[0])for u,v in zip(W,W[1:]))
def local(W):
 # A left neighbor's first glyph can be changed by its own incoming swap. This never
 # affects a final heavy for length >=4; if length 3 only ...cth could change.
 # Incoming only replaces a vowel by ktpfrlh: never creates or destroys initial c;
 # no preceding swap for length 2. Thus a one-word context on each side suffices.
 M=Counter(W);d=E.mode(W)
 rows={}
 for w in M:
  L=set();allhit=set();n=0
  for a,b in product([None]+list(M),repeat=2):
   if not a and not b and len(W)>1:continue
   if None not in (a,b) and len(W)<3:continue
   if a or b:
    if not Counter(x for x in (a,w,b)if x)<=M:continue
   t=[x for x in (a,w,b)if x];p=int(bool(a))
   x=E.shifted(E.clean(v)[0]for v in t)[p]
   j=E.match(w,x,d)[0];L.add(j or -1);allhit.add(j is not None);n+=1
  rows[w]=dict(n=n,rows=sorted(L),matched=sorted(allhit),count=W.count(w))
 return rows
def check_context():
 # Every separation type and reset, with an order-dependent example on genuine raw words if possible.
 cases=['sh','ar','eta','ach','ath','esh','aah','oth','cth','ak','ty','or','of','ych','th','kk','a']
 n=0
 for a,b,c in product(cases,repeat=3):
  u,v=E.shifted([a,b])
  assert E.swap(v,c)==E.swap(b,c)
  n+=1
 return n
def witness(W):
 b=E.summary(W);target=b['matched']
 for i in range(len(W)):
  for j in range(i+1,len(W)):
   V=W.copy();V[i],V[j]=V[j],V[i]
   z=E.summary(V)
   if z['matched']!=target:
    return dict(i=i+1,j=j+1,before=b['matched'],after=z['matched'],changed=[e for e in z['events']if not next(t for t in b['events']if e['raw']==t['raw'])['line']==e['line']])
 return None
def main():
 W=E.quoted
 assert not consecutive(W)
 cert=proof(W);assert len(cert['raw'])==22
 T0=[w for k,i,w in T.words(T.dossier(T.sample('IT'),'p1')['f103r']) if T.clear(w)][:23]
 control=['dar','dar','otaiin','dal','ykaiin','cthar','shey']
 b=base(control);n=0;expected=[Counter(),Counter(),Counter()]
 for perm in set(permutations(control)):
  n+=1
  for i in range(3):
   expected[i][diffs(perm,i+1,b)]+=1
 assert all(expected[i]==census(control,i+1)for i in range(3))
 trials={}
 for kind in (1,2,3):
  counts=census(W,kind);total=sum(counts.values())
  trials[kind]=dict(total=total,unchanged=counts[0],fraction=counts[0]/total,distribution=counts)
  assert counts[0]<total
 toy=next((list(t)for t in permutations(T0,2)if witness(list(t))),None)
 assert toy is not None
 rows=local(W);assert all(t['matched']==[True]for t in rows.values())
 # independently derive no-swap order count: inclusion-exclusion in closed form
 from math import comb
 H=pair_costs(W,3);V=set.union(*(set(x)for x in H.values()))
 assert all(set(a)==V and set(a.values())=={2}for a in H.values())
 den=prod(factorial(k)for k in Counter(W).values())
 no_swap=sum((-1)**i*comb(len(H),i)*comb(len(V),i)*factorial(i)*factorial(len(W)-i) for i in range(min(len(H),len(V))+1))//den
 assert no_swap==trials[3]['unchanged']
 print(json.dumps(dict(cert=cert,n_source_left=len(H),n_source_right=len(V),local_reachable=rows,
        IT_control_local=local(T0),IT_control_swap=witness(T0),toy=toy,toy_swap=witness(toy),
        examples=control,n_permutations=n,check_distributions=expected,
        context_checks=check_context(),census=trials),indent=2,sort_keys=True))
if __name__=='__main__':main()


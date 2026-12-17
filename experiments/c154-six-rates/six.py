"""Circular-mask compatibility under the two-window interpretation. Integer only."""
import hashlib,json,sys
from pathlib import Path
from collections import Counter
from datetime import date

def ser(x):
 return (json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode()
def fp(x):
 return hashlib.sha256(ser(x)).hexdigest()
PROBES=[365,366,730,731,1095,1096,1460,1461,1826,1827,2191,2192,3652,3653]
SAMPLE=(239,242,334,53)

def bounds(d,t,minc):
 return range(max(minc,-(-d*(2*t-1)//2000)),min(d,d*(2*t+1)//2000)+1)
def cond(d,o):
 a=bounds(d,403,239-o);b=bounds(d,291,242-o);j=bounds(d,580,1-o)
 if not a or not b or not j:return False
 for x in bounds(d,856,a.start):
  for y in bounds(d,862,b.start):
   if not any(max(x,y)<=z<=x+y for z in bounds(d,985,j.start)):continue
   if y<x or (y<d and y-x<3):continue
   if 239*((y-x+2)//3)<=x+o:return True
 return False
def replay():
 old=[];cases=[]
 for o in (0,1):
  ns=[n for n in range(242,4097) if cond(n-o,o)]
  old.append([ns[0],len(ns),fp(ns),[int(n in ns)for n in PROBES[:8]]])
  cases.append(ns)
 return old,cases

def geometry(n,B,J,c,r):
 a,b,h,z=r;e=b-a;S=h+e;d=2*B-J
 # A negative test here already certifies impossibility.
 if c<1 or B<b*c or d<e*c+max(0,B-S*c) or not B<=J<=n:return -1
 maxq=S+d-c*e
 if not (0<a<b<=h+e and 0<=z<b and B<n and n-B>=h*c and
         maxq-b<=a and maxq-b<b-z and maxq-1-z<S and d-e*c<=min(h-1,a)):
  return 0 # proof not promised for other parameters
 return 1

def realize(n,B,J,c,r,only):
 a,b,h,z=r;e=b-a;S=h+e;d=2*B-J
 v=geometry(n,B,J,c,r)
 assert v!=0,'uncovered parameters'
 if v<0:return ()
 cap=S+d-c*e
 # q = size of component containing phase zero.
 for q in range(b,min(cap,B-(c-1)*b)+1):
  if only and 0<q-b<=z:continue
  if c==1:
   if q!=B or d!=e+max(0,B-S):continue
   return (q,)
  extra=d-e*c-max(0,q-S)-max(0,B-q-S*(c-1))
  if extra<0:continue
  u,w=divmod(B-q,c-1)
  return (q,)+(u,)*(c-1-w)+(u+1,)*w
 return ()

def make(n,B,J,qs,r):
 a,b,h,z=r;e=b-a
 x=2*B-J-e*len(qs)-sum(max(q-h-e,0) for q in qs)
 assert x>=0 and (x==0 or len(qs)>1)
 s=-(qs[0]-1-z);T=set()
 for i,q in enumerate(qs):
  T.update(((s+h+b-1)%n,(s+h+q-1)%n))
  s+=q+h-(x if not i else 0)
 return T

def measure(n,T,r):
 # Each marked day contributes the mask of shifts putting that day into each window.
 a,b,h,z=r;F=(1<<n)-1
 def coverage(origin,k):
  X=0;bar=(1<<k)-1
  for t in T:
   y=bar<<((t-origin-k+1)%n)
   X|=(y&F)|(y>>n)
  return X
 A=coverage(0,a);D=coverage(h,b)
 assert not A&1 and D&1 and (h+z)%n in T
 c=(D&~((D<<1)|(D>>(n-1)))).bit_count()
 alone=not any(i!=z and (h+i)%n in T for i in range(b))
 return D.bit_count(),(A|D).bit_count(),c,alone
def verify(n,B,J,c,r,only,qs):
 if not qs:return
 T=make(n,B,J,qs,r)
 B0,J0,c0,u=measure(n,T,r)
 assert (B,J,c)==(B0,J0,c0) and (not only or u)

def toy():
 # One complete tiny event space for each geometry. Build success sets from shifts directly.
 compare=checked=made=accepted=0
 for r in [(2,3,3,1),(3,4,3,1),(3,4,4,1),(4,5,5,2),(3,5,4,0),(2,3,2,1)]:
  a,b,h,z=r
  for n in range(h+b,16):
   days=[i for i in range(a,n) if i!=h+z]
   good=set()
   for mask in range(1<<len(days)):
    T={h+z}|{i for j,i in enumerate(days) if mask>>j&1}
    A={y for y in range(n) if any((y+i)%n in T for i in range(a))}
    C={y for y in range(n) if any((y+h+i)%n in T for i in range(b))}
    u=len(T&set(range(h,h+b)))==1
    B,J,c=len(C),len(A|C),sum((i-1)%n not in C for i in C)
    assert measure(n,T,r)==(B,J,c,u)
    compare+=1
    if B==n:continue
    good.add((B,J,c,False))
    if u:good.add((B,J,c,True))
   for B in range(b,n):
    for J in range(B,n+1):
     for c in range(1,B//b+1):
      if geometry(n,B,J,c,r)==0:continue
      for only in (False,True):
       qs=realize(n,B,J,c,r,only)
       assert bool(qs)==((B,J,c,only) in good)
       verify(n,B,J,c,r,only,qs)
       checked+=1;made+=bool(qs);accepted+=int(bool(qs) and c>1)
 assert accepted
 assert (date(1390,7,20)-date(1390,4,15)).days+238==334
 assert (date(1390,9,11)-date(1390,7,20)).days==53
 for d in (97,1000,1999,2000):
  for t in (0,1,291,580,999,1000):
   assert list(bounds(d,t,0))==[k for k in range(d+1) if abs(2000*k-2*t*d)<=d]
 # Synthetic long arms, including one-tie necessity and a tunable cross-overlap.
 for B,J,c,f1,f2 in [(268,533,1,1,0),(242,481,1,1,1),(339,673,1,1,1),(600,1190,2,1,1),(550,1093,2,1,1)]:
  for only,yes in enumerate((f1,f2)):
   qs=realize(2500,B,J,c,SAMPLE,only)
   assert bool(qs)==yes
   verify(2500,B,J,c,SAMPLE,only,qs)
 return [compare,checked,made,accepted]

def summarize(rows):
 ns=sorted(set(r[0] for r in rows))
 groups=Counter(r[3]for r in rows)
 assert rows==sorted(set(rows))
 return [min(ns,default=-1),len(ns),len({x[:3] for x in rows}),len(rows),fp(ns),fp(rows),[int(n in ns) for n in PROBES],sorted(groups.items())]
def score(cases):
 out=[]
 for o,ns in enumerate(cases):
  count=0;arr=[[],[]]
  for n in ns:
   for B0 in bounds(n-o,291,242-o):
    for U0 in bounds(n-o,580,1-o):
     B=B0+o;J=U0+o
     count+=1
     for c in range(1,B//242+1):
      for only,rows in enumerate(arr):
       qs=realize(n,B,J,c,SAMPLE,only)
       if not qs:continue
       verify(n,B,J,c,SAMPLE,only,qs)
       rows.append((n,B,J,c))
  assert set(arr[1])<=set(arr[0])
  out.append([len(ns),count,*map(summarize,arr)])
 return out

# C153-N. Use C152 geometry but optimize the span of the reference run first.
def nested(n,B,J,c,r,t1,kind):
 a,b,h,z=r;t2=h+z;e=b-a;d=2*B-J
 state=geometry(n,B,J,c,r)
 if state<0:return ()
 assert state
 S=h+e;surplus=d-e*c;cap=S+surplus
 assert 0<=t1<a and 0<t2-t1<=a and cap-b<=t2-a
 assert z-b+1+surplus<=t1-a+1   # the preceding run cannot touch anchor shifts
 assert cap-b<=t2-t1
 for q in range(min(cap,B-b*(c-1)),b-1,-1):
  span=q-b
  if kind==2 and span: continue
  if kind==1 and 0<span<=z:continue
  if c==1:
   if q!=B or d!=e+max(q-S,0):continue
   qs=(q,)
  else:
   if surplus<max(q-S,0)+max(0,B-q-S*(c-1)):continue
   u,v=divmod(B-q,c-1)
   qs=(q,)+(u,)*(c-1-v)+(u+1,)*v
  return (B-c*e+t2-t1-span,qs)
 return ()

def testguards(n,B,J,c,r,t1):
 a,b,h,z=r;t2=h+z;e=b-a
 x=2*B-J-e*c;span=h+e+x-b
 return (geometry(n,B,J,c,r)!=0 and 0<=t1<a and
  0<t2-t1<=a and span<=min(t2-a,t2-t1) and z-b+1+x<=t1-a+1)

def wider(n,T,r,t1,m,goal):
 # From the named date extend a chain of consecutive R-dates to the right.
 # stop is the last included day. The chain in R adds the union of these complete intervals.
 a,b,h,z=r;t2=h+z;F=(1<<n)-1
 assert t2 in T and min(T)>=a and m<=goal<=n
 X=0
 for day in T|{t1}:
  y=((1<<a)-1)<<((day-a+1)%n)
  X|=(y&F)|(y>>n)
 assert X.bit_count()==m
 assert X&((2<<t2)-1)==(2<<t2)-1
 def fill(stop):
  return X|(((1<<(stop-t2+a))-1)<<(t2-a+1))
 assert fill(t2)==X and fill(n-1)==F
 lo=t2;hi=n-1
 while lo<hi:
  mid=(lo+hi)//2
  if fill(mid).bit_count()>=goal:hi=mid
  else:lo=mid+1
 assert fill(lo).bit_count()==goal
 return lo

def toy153():
 import itertools as it
 examined=nt=seen=0
 for r,t1 in [((3,4,4,1),2),((3,4,3,1),2),((4,5,5,2),3),((3,5,4,0),2),((2,3,2,1),1)]:
  a,b,h,z=r;t2=h+z
  for n in range(h+b,16):
   free=[i for i in range(a,n) if i!=t2]
   data={}
   for bits in range(1<<len(free)):
    T={t2}|{v for j,v in enumerate(free) if bits>>j&1}
    B,J,c,one=measure(n,T,r)
    if B==n or not testguards(n,B,J,c,r,t1):continue
    V={p for p in range(n) if any((p+q)%n in T|{t1} for q in range(a))}
    for k in [0,1,2]:
     if k>0 and not one:continue
     if k>1 and min(T)<h:continue
     key=B,J,c,k
     data[key]=min(data.get(key,n+1),len(V))
    nt+=1
   for B in range(b,n):
    for J in range(B,n+1):
     for c in range(1,B//b+1):
      if not testguards(n,B,J,c,r,t1):continue
      for k in [0,1,2]:
       g=nested(n,B,J,c,r,t1,k);examined+=1
       key=B,J,c,k
       if not g: assert key not in data;continue
       m,qs=g
       assert data[key]==m
       T=make(n,B,J,qs,r)
       verify(n,B,J,c,r,k,qs)
       if k==2:assert min(T)>=h
       for goal in range(m,n+1):
        end=wider(n,T,r,t1,m,goal)
        R=T|{t1}|set(range(t2,end+1))
        assert R&set(range(a))=={t1}
        assert sum(any((p+q)%n in R for q in range(a)) for p in range(n))==goal
        seen+=1
 assert (date(1390,4,15)-date(1390,3,21)).days==25
 # A second early day either ties in window 2 or occupies the gap.
 for q in [242,243,295,296,337,338]:
  n=1123;J=2*q-max(3,q-334)
  for k in range(3):
   g=nested(n,q,J,1,SAMPLE,213,k)
   assert bool(g)==(k==0 or q==242 or k==1 and q>295)
   if not g:continue
   m,qs=g;T=make(n,q,J,qs,SAMPLE)
   assert m==413
   for A in [m,m+1,n-1,n]:
    wider(n,T,SAMPLE,213,m,A)
 return [nt,examined,seen]

def proof153(previous):
 old,cases=replay()
 assert len(previous)==2 and old==previous[0]
 assert ser(score(cases))==ser(previous[1])
 return [fp(old),fp(previous[1])],cases

def summarize153(before,after):
 ns=sorted(set(u[0] for u in after));pairs=set(u[:4] for u in after)
 assert before==sorted(set(before)) and after==sorted(set(after))
 cost=[m-(b-3*c) for n,b,j,c,m in before]
 return [len({u[0] for u in before}),len(before),fp(before),min(ns,default=-1),len(ns),len(pairs),len(after),fp(ns),fp(after),[int(n in ns) for n in PROBES],min(cost),max(cost)]

def score153(cases,previous):
 ans=[]
 for o,ns in enumerate(cases):
  initial=[[] for i in range(3)];final=[[] for i in range(3)]
  for n in ns:
   d=n-o
   for b in bounds(d,291,242-o):
    for j in bounds(d,580,1-o):
     B=b+o;J=j+o
     for c in range(1,B//242+1):
      for k in range(3):
       w=nested(n,B,J,c,SAMPLE,213,k)
       if not w:continue
       m,qs=w;row=(n,B,J,c)
       T=make(n,B,J,qs,SAMPLE)
       verify(n,B,J,c,SAMPLE,k,qs)
       if k==2:assert min(T)>=334
       initial[k].append(row+(m,))
       goals=[a+o for a in bounds(d,403,239-o) if a+o>=m]
       wider(n,T,SAMPLE,213,m,goals[0] if goals else m)
       for A in goals:final[k].append(row+(A,))
  for k in [0,1]:
   assert fp([r[:4] for r in initial[k]])==previous[1][o][k+2][5]
   assert set(final[k+1])<=set(final[k])
  ans.append([summarize153(x,y) for x,y in zip(initial,final)])
 return ans

import itertools
from functools import lru_cache

def rates(n,o,r):
 return all(abs(2000*(x-o)-2*t*(n-o))<=n-o for x,t in zip(r,(291,580,403,856,862,985)))

def rule154(n,x,y,z,a,b,h,t1,t2):
 # W1/W2 successes x,y; union z.
 if not (x<=y<=z<=n and z<=x+y):return False
 G=n-y;D=y-x;M=n-z
 if G<=0 or G>n-h-(b-a):return False
 if a*((D+b-a-1)//(b-a))+G+D>n-t2+t1:return False
 if D<b-a:return False
 if min(G,D//(b-a))==1 and M>max(0,G-h)+D-(b-a):return False
 return True

@lru_cache(maxsize=None)
def admissible(n,o):
 d=n-o;out=[]
 for x,y,z in itertools.product(*(bounds(d,t,0)for t in [856,862,985])):
  if not max(x,y)<=z<=x+y or y<x or (y<d and y-x<3) or 239*((y-x+2)//3)>x+o:continue
  L,H,U=x+o,y+o,z+o
  if rule154(n,L,H,U,239,242,334,213,387):out.append((L,H,U))
 return out

def lower154(cases,old):
 out=[];tocheck={}
 for o,ns in enumerate(cases):
  rr=[[],[],[]]
  for n in ns:
   for b,j in itertools.product(bounds(n-o,291,242-o),bounds(n-o,580,1-o)):
    B=b+o;J=j+o
    for c in range(1,B//242+1):
     for k in range(3):
      s=nested(n,B,J,c,SAMPLE,213,k)
      if not s:continue
      m,qs=s
      for a in bounds(n-o,403,239-o):
       if a+o>=m:rr[k].append((n,B,J,c,a+o))
  z=[]
  for k,r in enumerate(rr):
   assert fp(r)==old[1][o][k][8]
   tt=sorted({n for n,*_ in r if admissible(n,o)})
   z.append([min(tt,default=-1),len(tt),fp(tt),int(1095 in tt),int(1096 in tt)])
   tocheck[o,k]=r
  out.append(z)
 return out,tocheck

def covers154(n,T,a,b,h):
 return [sum(any((x-s-u)%n<w for x in T) for s in range(n)) for u,w in [(0,a),(h,b)]]
def direct154(n,T,a,b,h):
 W={s for s in range(n)if any((x-s)%n<a for x in T)}
 Y={s for s in range(n)if any((x-s-h)%n<b for x in T)}
 c=sum((i-1)%n not in Y for i in Y)
 return len(W),len(Y),len(W|Y),c

def certify154(row):
 n,o,k,B,J,c,A,L,H,U,s,r,v=row
 T,R,V=map(set,(s,r,v))
 assert k in (0,1,2)and o in (0,1)and 576<=n<=4096
 assert list(map(sorted,[T,R,V]))==[s,r,v]
 assert T<=R<=V<=set(range(n))
 assert not T&set(range(239)) and R&set(range(239))=={213}
 assert 387 in T
 if k:assert T&set(range(334,576))=={387}
 if k==2:assert not T&set(range(239,334))
 assert direct154(n,T,239,242,334)[1:]==(B,J,c)
 assert direct154(n,R,239,242,334)[0]==A
 assert direct154(n,V,239,242,334)[:3]==(L,H,U)
 assert rates(n,o,[B,J,A,L,H,U])
 assert cond(n-o,o) and (L,H,U) in admissible(n,o)

def mark154(n,i,d):
 if d<=0:return 0
 y=((1<<d)-1)<<(i%n)
 return (y&((1<<n)-1))|(y>>n)
def holes154(n,ss,a=239,b=242,h=334):
 x=y=blocked=0
 for i,p in ss:
  x|=mark154(n,i+1,p-a);y|=mark154(n,i+1-h,p-b)
  blocked|=mark154(n,i+1,p-1)
 return n-x.bit_count(),n-y.bit_count(),n-(x&y).bit_count(),blocked

def fitting154(n,blocked,R):
 # Rotate all forced dates in the opposite direction; the first free offset is enough.
 F=(1<<n)-1;t=F^blocked;possible=F
 for r in R:possible&=(t>>r)|(t<<(n-r))
 if possible:return (possible&-possible).bit_length()-1
 return None
def fill154(n,ss,R,a,off):
 V=R|{(j-off)%n for i,p in ss for j in (i,i+p)}
 for k,(i,p)in enumerate(ss):
  stop=ss[k+1][0] if k+1<len(ss) else n
  for y in range(i+p+a,stop,a):V.add((y-off)%n)
 return V

def layouts154(n,L,H,U):
 g=n-H;d=H-L;m=n-U
 for v in range(2,min(g,4,d//3)+1):
  t=d-3*v
  short=[242]*(t//3)+([239+t%3] if t%3 else [])
  if v==2:
   poss=[(i,g-i)for i in range(1,g)]
  else:
   poss=[]
   for i in [m-3,m,1,g//v]:
    for j in [1,m,m-3,(g-i)//(v-1),95,100]:
     if min(i,j)<1 or i+j+v-2>g:continue
     u,r=divmod(g-i-j,v-2)
     poss.append((i,j)+(u,)*(v-2-r)+(u+1,)*r)
  for vec in dict.fromkeys(poss):
   if any(t>334 for t in vec):continue
   big=[242+r for r in vec]
   lengths=big+short;slack=n-sum(lengths)
   if slack<174:continue
   for perm in [lengths,big[:2]+short+big[2:],lengths[::-1]]:
    for t0 in sorted({0,95-m,95}):
     if not 0<=t0<=slack:continue
     for j in range(1,len(perm)):
      for length in [0,50,95,slack//4,slack//3,slack//2]:
       trail=[0]*len(perm);trail[0]=t0
       if length+t0>slack:continue
       trail[(j+1)%len(perm)]+=length
       trail[j]+=slack-length-t0
       ss=[];p=0
       for x,gap in zip(perm,trail):
        ss.append((p,x));p+=x+gap
       assert p==n
       vl,vh,vu,mk=holes154(n,ss)
       if (vl,vh,vu)==(L,H,U):yield ss,mk

def seek154(n,o,k,choices):
 for B,J,c,A in choices:
  m,qs=nested(n,B,J,c,SAMPLE,213,k)
  T=make(n,B,J,qs,SAMPLE)
  end=wider(n,T,SAMPLE,213,m,A)
  R=T|{213,end}
  if direct154(n,R,239,242,334)[0]!=A: R=T|{213}|set(range(387,end+1))
  for L,H,U in admissible(n,o):
   for ss,mask in layouts154(n,L,H,U):
    off=fitting154(n,mask,R)
    if off is None:continue
    V=fill154(n,ss,R,239,off)
    row=[n,o,k,B,J,c,A,L,H,U,*map(sorted,(T,R,V))]
    certify154(row)
    return row

def solve154(surv):
 report=[];examples=[]
 for o in [0,1]:
  rr=[]
  for k in range(3):
   ns={}
   for n,*x in surv[o,k]:
    if admissible(n,o):ns.setdefault(n,[]).append(x)
   tests=sorted({*list(ns)[:2],1095,1096})
   found=[]
   for n in tests:
    if n not in ns or (found and n not in (1095,1096)):continue
    row=seek154(n,o,k,ns[n])
    if row:found.append(n);examples.append(row)
   rr.append([min(found,default=-1),int(1095 in found),int(1096 in found)])
  report.append(rr)
 return report,examples

def toy154():
 checked=bound=fit=0
 for a,b,h,t1,t2 in [(2,3,3,1,3),(3,4,3,2,4),(3,5,5,2,5)]:
  for n in range(h+b,13):
   rest=[i for i in range(n) if i not in (t1,t2)]
   for mask in range(1<<len(rest)):
    V=sorted({t1,t2}|{r for i,r in enumerate(rest)if mask>>i&1})
    ss=[(i,j-i) for i,j in zip(V,V[1:]+[V[0]+n])if j-i>a]
    x,y,z,c=direct154(n,set(V),a,b,h)
    L,H,U,m=holes154(n,ss,a,b,h)
    assert (L,H,U)==(x,y,z)
    checked+=1
    if y<n and n-y<=n-h-(b-a) and t2-t1<=a:
     assert rule154(n,x,y,z,a,b,h,t1,t2);bound+=1
    for W in [{t1,t2},set(range(a))]:
     have=any(not any((m>>((w+off)%n))&1 for w in W)for off in range(n))
     assert have==(fitting154(n,m,W) is not None)
     fit+=1
 return [checked,bound,fit]

def main154():
 if not __debug__:raise RuntimeError('Keep assertions enabled')
 if sys.argv[1:]==['--toys']:
  assert toy154()==[5840,1354,11680];print('Six-rate circle toys passed.');return
 assert sys.argv[1:] in (['--exact'],['--aggregates'])
 oldbytes=(Path(__file__).resolve().parent.parent/'c152-circles'/'expected.jsonl').read_bytes()
 b153=(Path(__file__).resolve().parent.parent/'c153-nested'/'expected.jsonl').read_bytes()
 raw=Path(__file__).with_name('expected.jsonl').read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='57c6e97555af615a4a4cc04b621981614ad9668978388543059560de694d85c4'
 refs,saved,s0,w0=map(json.loads,raw.splitlines())
 previous=list(map(json.loads,oldbytes.splitlines()));old153=list(map(json.loads,b153.splitlines()))
 assert [fp(x) for x in old153]==refs and [fp(x) for x in previous]==old153[0]
 for row in w0:certify154(row)
 for o in range(2):
  for k in range(3):
   m,nn,hh,t1,t2=saved[o][k]
   assert nn<=old153[1][o][k][4] and len(hh)==64
   ns={r[0] for r in w0 if r[1:3]==[o,k]}
   assert [min(ns),int(1095 in ns),int(1096 in ns)]==s0[o][k]==[m,t1,t2]
 if sys.argv[1:]==['--exact']:
  p,ns=proof153(previous)
  assert p==old153[0] and score153(ns,previous)==old153[1]
  low,tocheck=lower154(ns,old153);assert low==saved
  s,w=solve154(tocheck);assert (s,w)==(s0,w0)
 print('Verified',len(w0),'artificial witnesses. Minimum periods:',[[v[0]for v in row]for row in s0])
if __name__=='__main__':main154()

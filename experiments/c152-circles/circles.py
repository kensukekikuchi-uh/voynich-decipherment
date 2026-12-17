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

def audit152(pre,rows):
 old,ns=replay()
 assert pre==old
 assert len(rows)==2
 for o,(nall,nraw,p,u) in enumerate(rows):
  assert nall==len(ns[o])
  assert nraw==sum(len(bounds(n-o,291,242-o))*len(bounds(n-o,580,1-o)) for n in ns[o])
  for low,nn,np,nc,h1,h2,flags,counts in [p,u]:
   assert (low in ns[o]) if nn else low==-1
   assert 0<=nn<=nall and nn<=np<=nraw and np<=nc
   assert len(flags)==len(PROBES) and len(h1)==len(h2)==64
   assert sum(k for c,k in counts)==nc
   assert all(1<=c<=4 and k>0 for c,k in counts)
   assert all(f in [0,1] and (not f or n in ns[o]) for n,f in zip(PROBES,flags))
  assert all(p[i]>=u[i] for i in [1,2,3])
  assert all(x>=y for x,y in zip(p[-2],u[-2]))
  assert all(no<=dict(p[-1]).get(c,0) for c,no in u[-1])
  if p[3]==u[3]: assert u==p
 return ns

def main():
 if not __debug__:raise RuntimeError('Keep assertions enabled')
 if sys.argv[1:]==['--toys']:
  assert toy()==[30620,1910,233,64];print('Tiny circles and direct coverage checked.');return
 assert sys.argv[1:] in (['--exact'],['--aggregates'])
 raw=Path(__file__).with_name('expected.jsonl').read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='81609bf7d2b7b2efdfbe59fda2159c1a959183dcc46ceae7d637e1ae700f902d'
 p,r=map(json.loads,raw.splitlines())
 ns=audit152(p,r)
 if sys.argv[1:]==['--exact']: assert ser(p)+ser(score(ns))==raw
 print('Minima and feasible sizes, ordered I/P, I/U, O/P, O/U:',[v[:2] for row in r for v in row[2:]])
if __name__=='__main__':main()

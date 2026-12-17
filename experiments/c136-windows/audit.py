"""Integer-count necessary conditions on four circular window controls. Python 3.10+."""
import hashlib, itertools as it, json
from pathlib import Path
def ser(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def fp(x):return hashlib.sha256(ser(x)).hexdigest()
# published number of distinct starts k, and rounded rates per thousand
WIN=[(239,856,403),(242,862,291),(44,449,149),(266,1000,899)]
UNION=(1,985,580)
CANDIDATES=[365,366,730,731,1095,1096,1460,1461]
def interval(d,t,lower):
 return range(max(lower,((2*t-1)*d+1999)//2000),min(d,((2*t+1)*d)//2000)+1)
def hits(n,o,w):
 k,a,b=w
 d=n-o
 B=interval(d,b,k-o)
 if not B:return ()
 return interval(d,a,B.start)
def necessary(n,k,j,x,y):
 assert 0<k<j<=n and k<=x<=n and j<=y<=n
 if y<x:return False
 if y<n and y-x<j-k:return False
 return k*((y-x+j-k-1)//(j-k))<=x
def toys():
 cnt=0
 for n in range(1,10):
  for mask in range(1,1<<n):
   T={i for i in range(n) if mask>>i&1}
   f=[0]
   for k in range(1,n+1):
    H={j for j in range(n) if any((i+j)%n in T for i in range(k))}
    f.append(len(H));assert f[-1]>=k
    assert len(H-{0})>=k-1
    if k>1:assert f[-1]-f[-2]<=f[-2]-f[-3]
    for b in range(1,k):assert necessary(n,b,k,f[b],f[k])
   cnt+=1
  for a in range(n):
   for mask in range(1,1<<n):
    P={i for i in range(n) if mask>>i&1}
    H={(a-i)%n for i in P}
    assert len(H)==len(P) and len(H-{0})>=len(P)-1
  for t in range(1001):
   for k in (0,n//2,n):
    assert list(interval(n,t,k))==[u for u in range(k,n+1) if abs(2000*u-2*t*n)<=n]
 for t in (0,1,68,768,999,1000):
  assert list(interval(2000,t,0))==[u for u in range(2001) if abs(u-2*t)<=1]
 return cnt
def study():
 out=[]
 for o in (0,1):
  good=[[] for _ in range(6)]
  for n in range(min(w[0] for w in WIN),4097):
   H=[hits(n,o,w) if w[0]<=n else () for w in WIN]
   for i,x in enumerate(H):
    if x:good[i].append(n)
   if not (H[0] and H[1]):continue
   HU=hits(n,o,UNION)
   if not HU:continue
   P=[(x,y) for x,y in it.product(H[0],H[1]) if max(x,y)<=HU[-1] and HU[0]<=x+y]
   if P:good[4].append(n)
   if any(necessary(n,239,242,x+o,y+o) for x,y in P):good[5].append(n)
  out.append([[min(V,default=-1),len(V),fp(V),[int(n in V)for n in CANDIDATES]] for V in good])
 return out
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Run without -O')
 assert toys()==1013
 observed=ser(study())
 assert Path(__file__).with_name('expected.jsonl').read_bytes()==observed
 print('C136-W OK',hashlib.sha256(observed).hexdigest())

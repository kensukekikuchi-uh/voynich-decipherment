"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c139-joint/joint_width.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="29b2327347e7446246f3d7eb3e9049d929be1219c4d483510167dfbf33b710f6"
spec=importlib.util.spec_from_file_location("_verified140p139",src)
p139=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p139)
fp,digest,ser,tags=p139.fp,p139.digest,p139.ser,p139.tags
input99=p139.input99

from functools import reduce
from operator import or_,and_
import random
def prep140(raw,L):
 q,p=p139.prep139(raw,L)
 assert fp(p)=='8001d05fe49bb63fe6552aef086fc28dc7a8cbb66052d505ee2735d39513b4ab'
 for v in tags:
  A,B,M=q[v+'C'];a,b,m=q[v+'D']
  assert M==m
  assert all(x[0]==y[0] and x[2:]==y[2:]for x,y in [(A,a),(B,b)])
 return q,p
def active140(t,mask):
 return [i for i in range(len(t))if mask>>i&1]
def feas140(A,B,M,mask,W,link=None):
 # W bounds free slots, link the explicitly shared slots.
 if link is None:link=W
 ids=active140(M,mask)
 if not ids:return all(n<=b-a<=n*W for t in [A,B]for a,b,n in t[2])
 if W==link:
  def take(t):return t[:3]+([t[3][i] for i in ids],)
  return bool(p139.path139(take(A),take(B),[M[i]for i in ids],W,True))
 # Only used with distinct bounds. Enumerate all feasible insertions
 # in increasing-domain order; neighbor spans must have room at width W
 # once no future linked variable separates the endpoints.
 tuples={}
 for d,t in enumerate([A,B]):
  for g,(a,b,n) in enumerate(t[2]):
   q=[(j,i) for i,(y,j) in enumerate(t[3]) if y==g and i in ids]
   if not q and not n<=b-a<=n*W:return False
   for k,(j,i)in enumerate(sorted(q)):
    tuples[i,d]=(g,j,a,b,n,k,len(q)-1-k)
 def ok(i,z,fixed):
  if z[1]-z[0]>link:return False
  for d in (0,1):
   g,j,a,b,n,k,h=tuples[i,d]
   x,y=z[2*d:2*d+2]
   l=-1;r=n
   for p,v in fixed.items():
    G,J,_,_,_,K,H=tuples[p,d]
    if g!=G:continue
    if l<J<j:l=J;a=v[2*d+1];k=tuples[i,d][5]-K-1
    if j<J<r:r=J;b=v[2*d];h=tuples[i,d][6]-H-1
   if not (j-1-l<=x-a<=(j-1-l-k)*W+k*link and r-1-j<=b-y<=(r-1-j-h)*W+h*link):return False
  return True
 def extend(fixed,rem):
  if not rem:return True
  tmp={}
  for i,seq in rem.items():
   v=[z for z in seq if ok(i,z,fixed)]
   if not v:return False
   tmp[i]=v
  i=min(tmp,key=lambda i:len(tmp[i]));v=tmp.pop(i)
  for z in v:
   fixed[i]=z
   if extend(fixed,tmp):return True
   fixed.pop(i)
  return False
 return extend({},{i:M[i]for i in ids})
def one140(A,B,M):
 n=len(M);full=(1<<n)-1
 cap=[None]*(full+1)
 for m in range(full+1):
  low=max([cap[m^(1<<i)] for i in active140(M,m)]+[8])
  if low==40 or feas140(A,B,M,m,low):cap[m]=low;continue
  hi=40
  while low+1<hi:
   mid=(low+hi)//2
   if feas140(A,B,M,m,mid):hi=mid
   else:low=mid
  cap[m]=hi
 assert cap[0]==8 and cap[-1]==40
 # Full cap40 witness already verified and baseline length bound 8 is exact.
 for m,v in enumerate(cap):
  assert all(cap[m^(1<<i)]<=v for i in active140(M,m))
  assert v==40 or feas140(A,B,M,m,v)
  assert v==8 or not feas140(A,B,M,m,v-1)
 table=[]
 for r in range(n+1):
  z=[v for m,v in enumerate(cap)if m.bit_count()==r]
  table.append([len(z),min(z),max(z),sum(v<=12 for v in z)])
 gates=[]
 for w in (8,12,39):
  ok=[m for m,v in enumerate(cap)if v<=w];high=max(m.bit_count()for m in ok)
  Q=[m for m in ok if m.bit_count()==high]
  minimal=[m for m,v in enumerate(cap) if v>w and all(cap[m^(1<<i)]<=w for i in active140(M,m))]
  gates.append([len(ok),high,len(Q),reduce(and_,Q).bit_count(),n-reduce(or_,Q).bit_count(),[sum(m.bit_count()==r for m in minimal)for r in range(n+1)],reduce(and_,minimal).bit_count()if minimal else 0])
 return [fp(cap),table,*gates,[int(feas140(A,B,M,full,40,39)),int(feas140(A,B,M,full,39,40))]]
def score140(d):return {v:one140(*d[v+'C'])for v in tags}
def toys140():
 R=random.Random(91410);cnt=0
 for trial in range(80):
  n=R.randint(3,8);k=R.randint(2,n)
  def draw():
   x=''.join(R.choice('j' if trial%3==0 else 'jk')for _ in range(n))
   return x,(0,n),[(0,n,k)],[(0,i)for i in R.sample(range(k),min(k,4))]
  A,B=draw(),draw();M=p139.match139(A,B)
  for m in range(1<<len(M)):
   ids=active140(M,m)
   for w,v in [(1,2),(2,1),(2,2),(3,3),(2,3),(3,2)]:
    def direct(S):
     z,C,_,t=S;I=[t[i][1]for i in ids]
     out=set()
     for p in p139.combinations(range(1,n),k-1):
      r=(0,)+p+(n,)
      if all(b-a<=(v if j in I else w)for j,(a,b)in enumerate(zip(r,r[1:]))):
       out.add(tuple(z[r[i]:r[i+1]]for i in I))
     return out
    assert bool(direct(A)&direct(B))==feas140(A,B,M,m,w,v)
    cnt+=1
 return cnt

def audit140(p,s):
 assert p==['8001d05fe49bb63fe6552aef086fc28dc7a8cbb66052d505ee2735d39513b4ab','7cfc5998e0a6fbf5d38d86fb393071d9cc601a129843c705f5674dfd1545d471']
 assert fp(s)=='8c25e24c75f17330f3a102fa5465deb2bd6b5961fb7788edc15263460c56b559'
 assert set(s)==set(tags)
 for h,z,a,b,c,t in s.values():
  assert len(h)==64 and [row[0]for row in z]==[1,8,28,56,70,56,28,8,1]
  assert sum(row[3]for row in z)==b[0]
  assert 0<a[0]<=b[0]<=c[0]<256
  assert len(t)==2 and set(t)<={0,1} and z[-1][1]==40
  for r in (a,b,c):
   assert len(r[5])==9 and 0<=r[3]<=r[1]<8 and 0<r[2]<=r[0]
def main():
 assert toys140()==4920
 if sys.argv[1:]==['--toys']:
  print('4920 direct checks passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit140(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('Three subset ledgers checked.');return
 assert len(sys.argv)==4,'use IVTFF_DIR ROOSTER_HAN_FILE BEE_HAN_FILE'
 raw={v:(Path(sys.argv[1])/name).read_bytes() for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 L=p139.p137.labels137(*(Path(f).read_text(encoding='utf-8').rstrip('\r\n')for f in sys.argv[2:]))
 d,a=prep140(raw,L)
 r=p139.score139(d)
 p139.audit139(a,r)
 assert [fp(a),fp(r)]==p and (d,a)==prep140(raw,L)
 assert score140(d)==s
 print('Earlier optima and all 768 subset widths reproduced.')
if __name__=='__main__':main()

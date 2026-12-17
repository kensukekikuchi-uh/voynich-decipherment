"""C149-C. Exact layout upper and lower counts from aggregates alone; no corpus access."""
from pathlib import Path
from math import comb,isqrt
from functools import lru_cache
from itertools import combinations,product
import json,hashlib,sys,random
assert __debug__
def ser(t):return (json.dumps(t,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
def radius(m,b):return isqrt(b)if m=='S'else b
def spend(m,e):return e*e if m=='S'else abs(e)if m=='L'else 0
def boxes(n,short,long,a=4):
 if min(short,long)<0:return 0
 f=n-a*short-(a+1)*long;j=short+long
 return comb(f+j,j)*comb(j,short) if f>=0 else 0
def gap(n,short,long,stop,a):
 if stop is None:return boxes(n,short,long,a)
 if not short+long:return 1
 # A last unused marker with length d may start at most at stop-1.
 k=short+long
 ans=0
 for d in (a,a+1):
  h=short-int(d==a)
  slack=min(n-d,stop-1)-(a*(k-1)+k-1-h)
  if 0<=h<k and slack>=0:ans+=comb(k-1,h)*comb(slack+k,k)
 return ans
def count(n,short,long,t,m,b,cert,a=4):
 k=len(t)-1;w=short+long-k
 assert 0<=w and boxes(n,short,long,a)>0
 start=max(0,k-long);end=min(short,k)
 targets=tuple((n-sum(t)-(a+1)*k+i,short-i,w-(short-i),comb(k,i))for i in range(start,end+1))
 # Encode the polynomial of unselected counts into digits. Each retained factor uses
 # <=w unused marks, so one multiplication has <=2w. Digit index j*base+s
 # uniquely encodes j=total marks and s=short marks, even before degree truncation.
 lim=min(w,short);base=2*lim+1
 # A coefficient, even before truncation, is bounded by all error sequences times
 # the number of marked unit sites in the concatenated gaps (at most 2w choices).
 R=radius(m,b)
 bits=((2*R+1)**len(t)*(2*(sum(t)+len(t)*R)+2)**(2*w)).bit_length()+1
 def shift(j,s):return bits*(base*j+s)
 unit=(1<<bits)-1
 cells=[(j,s)for j in range(w+1)for s in range(max(0,j-long),min(j,lim)+1)]
 mask=sum(unit<<shift(j,s)for j,s in cells)
 @lru_cache(None)
 def poly(z,stop):
  return sum(gap(z,s,j-s,stop,a)<<shift(j,s) for j,s in cells)
 @lru_cache(None)
 def viable(left,r,total):
  for d,_,_,_ in targets:
   h=abs(d-total)
   if not left:
    if not h:return True
   elif m=='S':
    if h*h<=left*r:return True
   elif h<=(left*r if m=='M'else r):return True
  return False
 state={(b,0):1}
 for idx,u in enumerate(t):
  nxt={};last=idx==k
  for (balance,total),v in state.items():
   r=radius(m,balance)
   stop=u-r if cert and not last else None
   for e in range(-min(u,r),r+1):
    key=balance-spend(m,e),total+e
    if not viable(k-idx,*key):continue
    y=(v*poly(u+e,stop))&mask
    if y:nxt[key]=nxt.get(key,0)+y
  state=nxt
 result=0
 for (_,x),v in state.items():
  for d,s,l,mult in targets:
   if d==x:result+=mult*((v>>shift(s+l,s))&unit)
 return result
def full(n,short,long,t,m,b,a=4):
 omega=boxes(n,short,long,a)
 A=count(n,short,long,t,m,b,False,a)
 assert A==count(n,short,long,t[::-1],m,b,False,a)
 B,C=[count(n,short,long,x,m,b,True,a) for x in [t,t[::-1]]]
 assert 0<=max(B,C)<=min(A,omega)
 flags=[int(v)for k in(1,243,330)for v in(100*k*max(B,C)>omega,100*k*A<=omega,k*A<=omega)]
 return [b,A,B,C,flags]
def direct(n,short,long,t,m,b,a=4):
 # Tiny layouts only; enumerate every occupied-site set, selected subset and legal orientation.
 N=Z=Y=J=rev=0
 def visit(pos,x,y,path):
  nonlocal N,Z,Y,J,rev
  if x+y==0:
   N+=1
   def orientation(p,t):
    count=cert=0
    for h in combinations(range(len(p)),len(t)-1):
     ends=[0]+[p[i][1]for i in h];starts=[p[i][0]for i in h]+[n]
     good=True;R=b
     for j,(l,r,T)in enumerate(zip(ends,starts,t)):
      z=radius(m,R)
      if abs(r-l-T)>z:break
      if j<len(h)and any(u>=l+T-z and u>=l and v<=r for u,v in p):good=False
      R-=spend(m,r-l-T)
     else:
      if good:assert count==0
      count+=1;cert+=int(good)
    return count,cert
   z,y1=orientation(path,t)
   z1,y2=orientation([(n-r,n-l)for l,r in path[::-1]],t[::-1])
   assert z==z1 and max(y1,y2)<=int(z>0)
   Z+=z;Y+=int(z>0);J+=y1;rev+=y2
   return
  if pos>=n:return
  visit(pos+1,x,y,path)
  if x and pos+a<=n:visit(pos+a,x-1,y,path+[(pos,pos+a)])
  if y and pos+a+1<=n:visit(pos+a+1,x,y-1,path+[(pos,pos+a+1)])
 visit(0,short,long,[])
 return N,Z,Y,J,rev
def toys149():
 rand=random.Random(149);counts=[0]*4
 for m in 'SLM':
  for ix in range(80):
   a=rand.choice([1,2,4]);k=rand.randrange(1,5);s=rand.randrange(k+1);l=k-s
   n=a*k+l+rand.randrange(5);t=[rand.randrange(7)for _ in range(rand.randint(1,k)+1)]
   b=rand.randrange(10)
   if ix==0:a,n,s,l,t,b=4,13,2,1,[3,5],9
   if ix==1:a,n,s,l,t,b=4,14,2,1,[0,0,0,1],0
   N,Z,Y,F,G=direct(n,s,l,t,m,b,a)
   assert N==boxes(n,s,l,a)
   assert full(n,s,l,t,m,b,a)[1:4]==[Z,F,G]
   counts[0]+=N;counts[1]+=int(Z>Y);counts[2]+=int(Z==0);counts[3]+=int(F!=G)
 assert min(counts)>0
 return counts
def calculate(ref):
 assert hashlib.sha256(ref).hexdigest()=='cbfad91d30b29cfa7039ea1f6b7935e468b2efee473841641c2c1e438ac2e78a'
 p,s=[json.loads(l)for l in ref.splitlines()]
 t=[5*h for h in p[2]];short=sum(p[3][1:4]);long=sum(p[3])-short
 n=p[-1]+3*short+4*long
 assert (n,short,long,len(t),sum(t))==(361,4,11,9,320)
 omega=boxes(n,short,long);select=comb(short+long,len(t)-1);assert select==p[6][0]
 return [omega,select,[full(n,short,long,t,m,row[0])for m,row in zip('SLM',s['A'][0])]]

def audit149(r):
 total,select,Q=r
 assert total==comb(15,4)*comb(305,15) and select==comb(15,8)
 assert [w[0]for w in Q]==[106,20,7]
 for _,a,b,c,g in Q:
  assert 0<=min(b,c)<=max(b,c)<=min(total,a)
  assert 0<=a<=total*select
  assert g==[int(x) for k in (1,243,330) for x in (100*k*max(b,c)>total,100*k*a<=total,k*a<=total)]
 return [[min(int(max(b,c)*10**9//total),10**9),min(-(-a*10**9//total),10**9)]for _,a,b,c,g in Q]
def main():
 if sys.argv[1:]==['--toys']:
  print(toys149());return
 assert sys.argv[1:]in[['--aggregates'],['--exact']]
 lines=Path(__file__).with_name('expected.jsonl').read_bytes().splitlines(keepends=True)
 assert len(lines)==3
 ref=lines[0]+lines[1]
 assert hashlib.sha256(ref).hexdigest()=='cbfad91d30b29cfa7039ea1f6b7935e468b2efee473841641c2c1e438ac2e78a'
 assert hashlib.sha256(lines[-1]).hexdigest()=='217c034696581a026da6c64ee3007a1ec50732790ec722b5861b7de52405a48c'
 values=json.loads(lines[-1])
 intervals=audit149(values)
 if sys.argv[1:]==['--exact']:
  assert toys149()==[6509,55,114,33]
  assert calculate(ref)==values
 print('Bounds per billion including endpoints, rounded outward: S, L, M',intervals)
if __name__=='__main__':main()

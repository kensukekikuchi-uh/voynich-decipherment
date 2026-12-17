"""Conditional inverse for the six-rate circle. Standard Python, no network, inputs are aggregates."""
from pathlib import Path
import hashlib, itertools, sys, json

def stamp(q):
 return hashlib.sha256((json.dumps(q,separators=(',',':'))+'\n').encode()).hexdigest()
def bar(N,first,k):
 assert 0<=k<=N
 r=((1<<k)-1)<<(first%N)
 return (r&((1<<N)-1))|(r>>N)
def hit(N,z,w,h=0):
 ans=0
 for d in z:ans|=bar(N,d-h-w+1,w)
 return ans
def holes(N,gaps,a,b,h):
 x=y=0
 for p,g in gaps:
  x|=bar(N,p+1,max(0,g-a))
  y|=bar(N,p+1-h,max(0,g-b))
 return x,y
def inversetoys():
 count=0
 for n in range(5,12):
  for s in range(1,1<<n):
   days=[i for i in range(n)if s>>i&1]
   gaps=[(i,j-i)for i,j in zip(days,days[1:]+[days[0]+n])]
   for a,b,h in [(2,3,2),(2,4,1),(3,3,2)]:
    F=(1<<n)-1
    x,y=holes(n,gaps,a,b,h)
    assert hit(n,days,a)==F^x and hit(n,days,b,h)==F^y
    assert all(bool(x>>j&1)==all((j+t)%n not in days for t in range(a))for j in range(n))
    assert all(bool(y>>j&1)==all((j+h+t)%n not in days for t in range(b))for j in range(n))
    count+=1
 toy=0
 for n in range(8,14):
  a,b,h=3,4,4
  for j in [4,5,6]:
   for s in range(1<<(n-8)):
    for left in range(2):
     T={j}|({3} if left else set())|{i+8 for i in range(n-8)if s>>i&1}
     y=hit(n,T,b,h)
     if y.bit_count()>=2*b:continue
     d=y.bit_count()-b
     if d>=h+b-j:continue
     assert all((j-i)%n<=d for i in T) and (j-d)%n in T
     R=T|{2}
     r=hit(n,R,a)
     movable={i for i in range(n)if hit(n,R|{i},a)==r}
     assert hit(n,movable,a)==r
     toy+=1
 return [count,toy]
def roundset(n,t):
 return [k for k in range(n+1) if abs(2000*k-2*t*n)<=n]
def inspect(old):
 prev,h,scores=old
 assert len(h)==2 and prev[1]=='b107cc4e83553a8e5c6407a09d2f9928e8435b190e707a24a95eed2ecd4996fe'
 assert len(scores)==2
 for local,(I,O) in scores:
  r,t,lo,hi,s,u,z,ties=local[:8]
  assert [r,t]==[lo,hi] and 0<z<t<r<500000000 and s==u==ties==1
  assert I[5][:3]==[1,73,1026] and O[5][:3]==[0,0,-1]
  assert I[2][:3]==[1,293,1026]
  for idx,k in [(2,293),(5,73)]:
   assert I[idx][3]==stamp([k if j==1026 else 0 for j in range(576,4097)])
 return [1026,293]
def findTV(n,rounded):
 B,J,A,L,H,U=rounded;a,b,h,i,j=239,242,334,213,387
 assert b<=B<2*b and B-b<b-53
 # All T must lie in the backward arc ending at j: otherwise they
 # either generate two runs or fall in forbidden W2 positions.
 d=B-b
 possible=[s for s in range(n)if (j-s)%n<=d]
 assert min(possible)>=a
 T=[j-d,j]
 assert j-d<h and len(set(T))==2
 y=hit(n,T,b,h)
 assert y.bit_count()==B and (y|hit(n,T,a)).bit_count()==J
 for w in range(n):
  fits=(hit(n,T+[w],b,h)==y)
  assert fits==(w in possible)
  if fits and w not in T:
   assert w in range(a,h) or w in range(h,j)
 R=sorted(T+[i]);x=hit(n,R,a)
 assert x.bit_count()==A
 allowed=[s for s in range(n) if (s>=a or s==i) and x==hit(n,R+[s],a)]
 assert allowed==[i]+list(range(a,j+1)) and hit(n,allowed,a)==x
 return [len(T),len(T),T,len(T)],[len(R),len(allowed),R,stamp(allowed)]
def cuts156(n,K,rsize):
 total=n-576+1
 starts=range(total-K+1)
 must=set(range(total))
 for i in starts:must.intersection_update(range(i,i+K))
 assert must==set(range(total-K,K))
 common=set(range(n))
 for l in range(total):common.intersection_update(range(-l,n-l))
 assert common==set(range(576))
 return [len(starts),len(must),min(must),max(must),len(common)-rsize]
def gaps156(n,rr):
 B,J,A,L,H,U=rr
 g=n-H;dd=H-L;m=n-U
 assert g>0 and dd==6 and m>dd-3 and g<=334 and g+3<=n-334
 # At least one and at most two gaps over 242. With one gap,
 # same-gap misses are disjoint and all other misses sum to three.
 left=n-484-g
 rows=[]
 for x in range(1,g):
  y=g-x
  for u in range(left+1):
   v=left-u
   if u>v:continue
   p=242+x;q=242+y
   a,b=holes(n,[(0,p),(p+u,q)],239,242,334)
   assert [n-a.bit_count(),n-b.bit_count()]==[L,H]
   s=(a&b).bit_count()
   assert s==max(0,min(x+3,y,95-u,50+u))
   assert (s==m)==(u<=80 and 12<=x<=127 and (u==80 or x in (12,127)))
   if s==m:
    assert u<v
    rows.append([x,y,u,v])
 assert rows==sorted(rows)
 return [2,0,len(rows),min(r[2]for r in rows),max(r[2]for r in rows),sum(r[2]==80 for r in rows),stamp(rows)]
def run156(old):
 n,K=inspect(old)
 rr=[]
 for t in [291,580,403,856,862,985]:
  (v,)=roundset(n,t);rr.append(v)
 t,r=findTV(n,rr)
 return [rr,t,r,cuts156(n,K,r[1]),gaps156(n,rr)]

def main():
 if not __debug__:raise RuntimeError('Keep assertions enabled')
 if sys.argv[1:]==['--toys']:
  assert inversetoys()==[12171,30];print('Toy masks and short arcs passed.');return
 assert sys.argv[1:] in (['--aggregates'],['--exact'])
 raw=Path(__file__).with_name('expected.jsonl').read_bytes()
 rr=(Path(__file__).resolve().parent.parent/'c155-sky'/'expected.jsonl').read_bytes()
 assert hashlib.sha256(rr).hexdigest()=='ec7d3359fa5fbf3a20e8242128754be128bfc082c0322fca5f1c75632dccdfaf'
 old=list(map(json.loads,rr.splitlines()));n,k=inspect(old)
 assert hashlib.sha256(raw).hexdigest()=='7a1b59c83fa447785790d5b9640f1a3399ac45bdc1a1ae10935265426dff1fd4'
 s=json.loads(raw)
 a,b,c,p,q=s
 assert a==[299,595,413,878,884,1011] and all(roundset(n,t)==[w]for t,w in zip([291,580,403,856,862,985],a))
 assert b==[2,2,[330,387],2]
 assert c[:3]==[3,150,[213,330,387]] and c[3]==stamp([213]+list(range(239,388)))
 assert p==[159,135,158,292,426]
 assert q[:6]==[2,0,276,0,80,116] and q[6]==stamp([[x,142-x,u,400-u]for x in range(12,128)for u in range(81)if u==80 or x in (12,127)])
 if sys.argv[1:]==['--exact']:assert s==run156(old)
 print('Forced offsets:',b[2],'; mandatory best-rate offsets',p[2:4],'; unrestricted large-gap profiles',q[2])
if __name__=='__main__':main()

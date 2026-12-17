"""Joint phase counts for the four reconstructed f27r windows, from C160 aggregates."""
import hashlib,itertools,json,math,sys
from pathlib import Path
def ser(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def fp(x):return hashlib.sha256(ser(x)).hexdigest()
def arc(n,window,day):
 a,k=window
 assert 0<=a<=a+k-1<n and 0<=day<n
 return {(day-u)%n for u in range(a,a+k)}
def cover(n,window,days):
 return set().union(*(arc(n,window,d)for d in days))
def summary(N,u,v,w,a,b):
 n,m,l=N
 D=math.lcm(*N)
 assert max(0,u+v-n)<=w<=min(u,v) and a<=m and b<=l
 x,y,z=(p*(D//q)for p,q in zip((w,a,b),N))
 return [u,v,w,a,b,[w*a*b,n*m*l],[u*v*a*b,n*n*m*l],[max(0,x+y+z-2*D),min(x,y,z),D]]
def same(N,abc):
 n,m,l=N
 assert m==l
 # One solution per pair of residues modulo n and m that agree modulo their gcd.
 a,b,c=abc
 d=math.gcd(n,m)
 n1=[0]*d;n2=[0]*d
 for i in a:n1[i%d]+=1
 for i in b&c:n2[i%d]+=1
 return [sum(k*j for k,j in zip(n1,n2)),math.lcm(*N)]
def full(n,A,B,x,y):
 assert x in range(A[0],sum(A)) and y in range(B[0],sum(B))
 assert sum(A)<=B[0]
 Tday={y}
 for k in range(n):
  if A[0]<=k<sum(A) or B[0]<=k<sum(B):continue
  T=Tday|{k}
  TA=cover(n,A,T);TB=cover(n,B,T)
  RA=TA|arc(n,A,x)
  yield k,(len(RA),len(TB),len(TA|TB)),RA&TB
def extract160(data):
 assert len(data)==2 and all(len(q)==4 for q in data)
 r=data[0][1]
 for g in data:
  for a,b in zip(g[1],r):
   assert a[:3]+a[5:]==b[:3]+b[5:] and a[3]==a[4] and a[5]==1 and a[12]==3
  assert g[1][0][3]>g[1][1][3]==g[1][2][3]
 assert [x[8]for x in r]==[3,2,2,1,1]
 assert [x[:3]for x in r]==[[1026,231,239],[1026,565,242],[1026,231,481],[296,61,44],[296,2,266]]
 assert [x[6]for x in r]==[4,5,9,1,8]
 return r
def solve(data):
 r=extract160(data)
 i,j,h,a,b=r;N=[i[0],a[0],b[0]]
 loose=summary(N,i[9],j[9],i[9]+j[9]-h[9],a[9],b[9])
 match=[(d,E)for d,tot,E in full(N[0],i[1:3],j[1:3],444,618) if list(tot)==[i[10],j[10],h[10]]]
 assert len(match)==1
 U=match[0][1]
 V=arc(N[1],a[1:3],100)
 W=arc(N[2],b[1:3],165)
 assert [len(V),len(W)]==[a[10],b[10]]
 tight=summary(N,i[10],j[10],len(U),len(V),len(W))
 assert all(x<=y for x,y in zip(tight[:5],loose[:5]))
 corr=same(N,(U,V,W))
 order=list(map(sorted,(U,V,W)))
 assert corr[0]==sum(all(q%n in v for n,v in zip(N,(U,V,W)))for q in range(corr[1]))
 return [N,len(match),len(U),fp(order[0]),[fp(x)for x in order[1:]],loose,tight,[tight[5][0],loose[5][0]],corr]
def toys161():
 hits=edges=checks=0
 def mat(n,mask,T):
  return {s for s in range(n) if any((s+d)%n in T for d in range(mask[0],sum(mask)))}
 for n in range(4,20):
  for a,b,j in ((1,1,n-1),(2,1,n-1),(1,2,n-2),(2,2,n-2)):
   A=(0,a);B=(j,b)
   x=a-1;y=j
   for k,(u,v,m),H in full(n,A,B,x,y):
    T={k,y};R=T|{x}
    F,G,L=mat(n,A,R),mat(n,B,T),mat(n,A,T)
    assert (u,v,m)==(len(F),len(G),len(G|L))
    assert H==F&G and 0 in H and len(G&L)==v+len(L)-m
    hits+=1
 for n in range(2,17):
  for m in range(2,14):
   N=[n,m,m];D=math.lcm(n,m)
   U=arc(n,(0,n//2),0);V=arc(m,(1,1),1);W=arc(m,(0,(m+1)//2),0)
   assert same(N,(U,V,W))==[sum(q%n in U and q%m in V and q%m in W for q in range(D)),D]
   edges+=1
 for m in range(1,6):
  sets=[{i for i in range(m)if s>>i&1}for s in range(1<<m)]
  extrema={}
  for x,y,z in itertools.product(sets,repeat=3):
   key=(len(x),len(y),len(z));h=len(x&y&z)
   extrema.setdefault(key,set()).add(h)
  for (w,x,y),counts in extrema.items():
   q=summary([m]*3,w,w,w,x,y)
   assert q[-1]==[min(counts),max(counts),m]
   checks+=1
 return [hits,edges,checks]

def main():
 if not __debug__:raise SystemExit('Assertions required')
 if sys.argv[1:]==['--toys']:
  check=toys161()
  assert check==[544,180,440]
  print('PASS: direct comparisons on toy instances',check)
  return
 if sys.argv[1:]not in (['--aggregates'],['--exact']):raise SystemExit('--toys | --aggregates | --exact')
 raw=Path(__file__).with_name('expected.jsonl').read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='1d0e3b7b9768c01f9c871db39ed3211a771466d94ef7dbbea3abde94e62d98e4'
 q=json.loads(raw);N,k,h,ah,bh,A,B,frac,joint=q
 assert ser(q)==raw and N==[1026,296,296] and k==1 and h==B[2]
 assert A==summary(N,878,884,878+884-1011,133,296)
 assert B==summary(N,413,299,79,44,266) and frac==[B[5][0],A[5][0]]
 U,V,W=[{i%n for i in range(i0,i1)}for n,(i0,i1) in zip(N,[(-25,54),(-4,40),(-102,164)])]
 assert [ah,*bh]==[fp(sorted(p))for p in (U,V,W)]
 assert joint==same(N,(U,V,W))
 if sys.argv[1:]==['--exact']:
  prev=(Path(__file__).parent.parent/'c160-calendar70'/'expected.jsonl').read_bytes()
  assert hashlib.sha256(prev).hexdigest()=='86916446950a23dd38074b141b565b2e84cfdba441fbb3b4402c02d704ea841b'
  assert ser(solve(json.loads(prev.splitlines()[2])))==raw
 print('PASS: joint fractions (broad, named, conditional, common step)',A[5],B[5],frac,joint)
if __name__=='__main__':main()

"""Arithmetic inference from aggregate records; requires no original text."""
from itertools import product,combinations_with_replacement
from pathlib import Path
from functools import lru_cache
import hashlib,sys,json,math,random
assert __debug__
def ser(z):return (json.dumps(z,separators=(',',':'),sort_keys=True)+'\n').encode('ascii')
def cost(r):return sum(t*t for t in r),sum(map(abs,r)),max(map(abs,r))
def mults(n,tot,S,L,M):
 # Enumerate absolute-value multisets first, then split signs by multiplicity.
 for mags in combinations_with_replacement(range(M+1),n):
  if cost(mags)!=(S,L,M):continue
  freq=[mags.count(k)for k in range(M+1)]
  for counts in product(*(range(t+1)for t in freq[1:])):
   if L-2*sum(k*m for k,m in enumerate(counts,1))!=tot:continue
   q=[0]*freq[0]
   for k,m in enumerate(counts,1):
    q.extend([-k]*m);q.extend([k]*(freq[k]-m))
   assert sum(q)==tot and cost(q)==(S,L,M)
   yield tuple(sorted(q))
def vals(r,model):
 n=len(r)
 S,L,M=cost(r);opt=[10**6]*3;tally=[0]*5
 def walk(i,delta,s,l,m,used):
  if i==n:
   if used==0 or (model==0 and used!=2):return
   assert delta==0
   for j,y in enumerate((s,l,m)):opt[j]=min(opt[j],y)
   for j,y in enumerate((s<S,l<L,m<M,s<S and l<L and m<M,s<S and l<=L and m<=M)):
    tally[j]+=int(y)
   return
  span=(n-i-1)*max(1,model)
  for step in range(max(-max(1,model),-delta-span),min(max(1,model),span-delta)+1):
   nused=used+abs(step)
   if model==0 and nused>2:continue
   v=abs(r[i]-5*step)
   walk(i+1,delta+step,s+v*v,l+v,max(m,v),nused)
 walk(0,0,0,0,0,0)
 return tally+opt

def oracle150(r,k):
 a,b,c=cost(r)
 P=[]
 for v in product(range(-max(1,k),max(1,k)+1),repeat=len(r)):
  if not any(v) or sum(v) or (k==0 and sum(x*x for x in v)!=2):continue
  P.append(cost([x-5*y for x,y in zip(r,v)]))
 return [sum(x<a for x,y,z in P),sum(y<b for x,y,z in P),sum(z<c for x,y,z in P),sum(x<a and y<b and z<c for x,y,z in P),sum(x<a and y<=b and z<=c for x,y,z in P),*map(min,zip(*P))]
def toys150():
 rng=random.Random(176)
 cases=[[0,0],[-7,7],[3,3,2],[-3,2,5],[4,4,1,-1]]
 for _ in range(70):cases.append([rng.randint(-5,5)for i in range(rng.randrange(2,6))])
 for r in cases:
  z=cost(r)
  P=sorted(u for u in combinations_with_replacement(range(-z[-1],z[-1]+1),len(r)) if sum(u)==sum(r)and cost(u)==z)
  assert P==sorted(mults(len(r),sum(r),*z))
  for k in range(3):
   v=vals(r,k)
   assert v==oracle150(r,k)==vals(r[::-1],k)
 return [len(cases),3*len(cases)]
def calculate150(ref):
 assert hashlib.sha256(ref).hexdigest()=='143421c901c8d45a9829392f69c655f3359274376083dea276d4e794aa3c1c18'
 a,b,c,d=map(json.loads,ref.splitlines())
 assert min(a[2])>=3 and len(a[2])==9 and sum(a[2])==64
 assert sum(a[3][1:4])==4 and sum(a[3])==15
 o=d[2][0]
 assert o[:5]==[6435,21,1,1,8]and o[5][-3:]==[[106,106],[20,20],[7,7]]
 assert [t[0]for t in b['A'][0]]==[106,20,7]
 def span(W):
  return [len(W)]+[[[min(z),max(z)]for z in zip(*row)]for row in zip(*W)] if W else [0,[],[],[]]
 def mass(n,j):
  poly=[1]
  for _ in range(n):
   poly=[sum(poly[max(0,t-2*j):t+1])for t in range(len(poly)+2*j)]
  return poly[j*n]-1
 tally=[9*8,mass(9,1),mass(9,2)];allsets=[];rows=[]
 for q in range(5):
  W=[]
  for r in mults(9,1+q,106,20,7):
   E=[vals(r,method)for method in range(3)]
   assert all(E[0][i]<=E[1][i]<=E[2][i] for i in range(5))
   assert all(E[0][i]>=E[1][i]>=E[2][i] for i in range(5,8))
   assert E[0]==oracle150(r,0)
   # Moving one unit between the two extremes is optimal among single transfers.
   assert E[0][5]==106+50-10*(max(r)-min(r))
   assert E[0][0]==sum(x-y>5 for x in r for y in r)
   W.append(E)
  rows.append(span(W));allsets.extend(W)
 assert allsets
 return [tally,rows,span(allsets)]

def audit150(x):
 n,rows,allrow=x
 assert n==[72,3138,180324]and len(rows)==5
 assert sum(a[0] for a in rows)==allrow[0]
 for i,row in enumerate(rows):
  if i%2==0:assert row==[0,[],[],[]] # total parity = absolute-sum parity
 for j in (1,2,3):
  for k in range(8):
   a,b=allrow[j][k]
   assert a==min(row[j][k][0]for row in rows if row[0])
   assert b==max(row[j][k][1]for row in rows if row[0])
   assert 0<=a<=b
   if k<5: assert b<=n[j-1]
 return allrow
def main():
 if sys.argv[1:]==['--toys']:
  assert toys150()==[75,225];print('225 toy comparisons passed');return
 assert sys.argv[1:]in[['--aggregates'],['--exact']]
 lines=Path(__file__).with_name('expected.jsonl').read_bytes().splitlines(keepends=True)
 assert len(lines)==5
 ref=b''.join(lines[:4]);answer=lines[4]
 assert hashlib.sha256(ref).hexdigest()=='143421c901c8d45a9829392f69c655f3359274376083dea276d4e794aa3c1c18'
 assert hashlib.sha256(answer).hexdigest()=='acd4078b111f81ad5eb937cd10dc3f05035680b36e40e3ba94bc787023efdaa3'
 r=audit150(json.loads(answer))
 if sys.argv[1:]==['--exact']:
  assert toys150()==[75,225] and ser(calculate150(ref))==answer
 print('Histograms, S improvements and strict three-way improvements:',r[0],[(a[0],a[3])for a in r[1:]])
if __name__=='__main__':main()

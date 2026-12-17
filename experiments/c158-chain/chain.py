"""Can a no-branch substitution chain satisfy a directional wedge gate? Synthetic only."""
import sys, math, hashlib, json, random, itertools
from collections import Counter
from pathlib import Path
from functools import lru_cache
def fp(x):
 return hashlib.sha256((json.dumps(x,separators=(',',':'))+'\n').encode()).hexdigest()
def adj(u,v):
 a=u^v
 return a!=0 and (a&(a-1))==0
def motifs(m):
 def next(z,p):
  if len(z)==m:
   yield tuple(z),tuple(p);return
  for e in range(min(4,max(p,default=-1)+2)):
   d=z[-1]^(1<<e)
   if d not in z:yield from next(z+[d],p+[e])
 yield from next([0],[])
def make(z,n):
 m=len(z)
 assert (n-1)//m<4096
 v=[16*(q^(q>>1))+(z[j]^((q%2)*z[-1])) for q,j in (divmod(i,m)for i in range(n))]
 assert len(set(v))==n and max(v)<1<<16 and all(adj(x,y)for x,y in zip(v,v[1:]))
 return v
def groups(n,b):
 return [(n*i//b,n*(i+1)//b)for i in range(b)]
def fullscore(v,cap,d):
 # No triangles in the binary hypercube. A wedge has a unique centre.
 pos={x:i for i,x in enumerate(v)}
 s=[0,0,0]
 for i,x in enumerate(v):
  around=[]
  for j in range(16):
   w=x^(1<<j)
   if w in pos and d<=abs(i-pos[w])<=cap:around.append(pos[w])
  for a,b in itertools.combinations(around,2):
   if d<=abs(a-b)<=cap:s[int(a<i)+int(b<i)]+=1
 return s
def brute(v,cap,d):
 ans=[0,0,0]
 for a,b,c in itertools.combinations(range(len(v)),3):
  if c-a>cap or min(b-a,c-b)<d:continue
  l=adj(v[a],v[b]);r=adj(v[b],v[c]);s=adj(v[c],v[a])
  if l+r+s==2:ans[0 if l and s else 1 if l and r else 2]+=1
 return ans
def choose2(x):return x*(x-1)//2
def kernel(n,b,m,cap):
 assert cap>=m
 margin=[[0]*m for _ in range(m)];rear=[[0]*m for _ in range(m)]
 # Gray neighbours differ by reflecting in the middle of a block of 2^(r+1) addresses.
 # All inter-block neighbours have the same local index k when the centre is at index j.
 tab=[[[0]*4 for k in range(m+1)]for j in range(m)]
 for lo,hi in groups(n,b):
  for i in range(lo,hi):
   q,j=divmod(i,m);first=i-j
   margin[j][min(m-1,hi-i-1)]+=1;rear[j][min(m-1,i-lo)]+=1
   for shift in (-1,1):
    offsets=[]
    for w in range(1,13):
     newq=q^((1<<w)-1)
     if (newq-q)*shift>0 and abs(newq-q)*m<cap+m:offsets.append(newq*m)
    for k in range(m):
     num=sum(lo<=base+k<hi and abs(base+k-i)<=cap for base in offsets)
     t=tab[j][k];p=0 if shift>0 else 2
     t[p]+=num;t[p+1]+=choose2(num)
 for array in (margin,rear):
  for row in array:
   for i in range(m-2,-1,-1):row[i]+=row[i+1]
 def screen(z):
  where={x:i for i,x in enumerate(z)}
  F=B=0
  for j,x in enumerate(z):
   k=where.get(x^z[-1],m)
   f,c,g,e=tab[j][k];F+=c;B+=e
   # Inter-block neighbours are farther than all neighbours inside this block.
   # Only the more distant member determines whether both fit.
   a=b=0
   for p in range(j+1,m):
    if adj(x,z[p]):F+=a*margin[j][p-j];a+=1
   for p in range(j-1,-1,-1):
    if adj(x,z[p]):B+=b*rear[j][j-p];b+=1
   F+=f*a;B+=g*b
  return F,B
 return screen
def summary(rows):
 f,m,b=map(sum,zip(*rows))
 d=[x-z for x,y,z in rows]
 pos=sum(x>0 for x in d);neg=sum(x<0 for x in d)
 n=pos+neg;num=sum(math.comb(n,j) for j in range(pos,n+1));den=2**n
 low=sum(d)-max(d)
 valid=int(f+b>=100 and n>=12)
 return [f,m,b,pos,d.count(0),neg,num,den,low,fp(rows),valid,int(valid and 20*f>=11*(f+b) and 100*num<=den and low>0)]
def evaluate(z):
 v=make(z,10800);rows=[]
 for cap,d in [(24,1),(8,1),(64,1),(24,1),(24,2),(24,1)]:
  r=[]
  for i,j in groups(len(v),23):
   g=v[i:j];s=fullscore(g,cap,d)
   assert s==fullscore(g[::-1],cap,d)[::-1]
   r.append(s)
  rows.append(summary(r))
 assert rows[0]==rows[3]==rows[5]
 return rows
def toy():
 n=fast=0
 for m in range(3,9):
  screen=kernel(97,5,m,12)
  for z,p in list(motifs(m))[:25]:
   v=make(z,97)
   u=[]
   for a,b in groups(97,5):
    row=v[a:b]
    for cap,d in [(12,1),(4,1),(16,2)]:
     s=fullscore(row,cap,d)
     assert s==brute(row,cap,d)==fullscore(row[::-1],cap,d)[::-1]
     if cap==12:u.append(s)
     n+=1
   assert screen(z)==(sum(w[0]for w in u),sum(w[2]for w in u));fast+=1
 assert summary([[0,0,0]]*23)[-2:]==[0,0]
 assert summary([[11,0,9]]*23)[-2:]==[1,1]
 return n,fast
def search():
 hit=[];allhit=[];checked=0;survived=0
 for m in range(3,17):
  screen=kernel(10800,23,m,24)
  for z,p in motifs(m):
   checked+=1;f,b=screen(z)
   if f+b<100 or 9*f<11*b:continue
   survived+=1
   score=evaluate(z)
   assert (f,b)==(score[0][0],score[0][2])
   if score[0][-1] and not hit:hit=[m,list(p),checked,score]
   if all(r[-1]for r in score):
    allhit=[m,list(p),checked,score]
    return [hit,allhit],checked,survived
 return [hit,allhit],checked,survived

def audit(a):
 assert fp(a)=='2dd794c5af133c71f2156a473374d77c217cb642fbfb96682f2ad4279bc43ba6'
 assert len(a)==2
 for m,p,rank,rows in a:
  assert len(p)==m-1
  z=[0]
  for e in p:z.append(z[-1]^(1<<e))
  assert (tuple(z),tuple(p)) in motifs(m)
  assert rank==sum(sum(1 for _ in motifs(t))for t in range(3,m))+next(i for i,(_,q)in enumerate(motifs(m),1)if tuple(p)==q)
  w=make(z,10800)[::-1];assert all(adj(u,v)for u,v in zip(w,w[1:]))
  assert rows==evaluate(z) and rows[0][-1]
 assert a[0][2]<a[1][2] and not all(r[-1]for r in a[0][3]) and all(r[-1]for r in a[1][3])
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Keep assertions enabled')
 assert toy()==(1020,68)
 if sys.argv[1:]==['--toys']:
  print('1020 toy scores and 68 screening totals matched.');sys.exit()
 assert sys.argv[1:] in (['--aggregates'],['--exact'])
 values=json.loads(Path(__file__).with_name('expected.jsonl').read_bytes())
 audit(values)
 if sys.argv[1:]==['--exact']:
  a,n,s=search()
  assert a==values and [n,s]==[22,4]
 print('First W and first six-way witnesses: block sizes',*[x[0] for x in values])

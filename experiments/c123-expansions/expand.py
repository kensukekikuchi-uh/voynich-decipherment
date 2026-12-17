"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c120-adjudication/adjudicate.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="db120d53c9e04ad1d017a1d7cac59e543f5d31cc1cec1f65902072d1fd66445c"
spec=importlib.util.spec_from_file_location("_verified123",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
tags=prev.tags
paper120=prev.paper120
anchors120=prev.anchors120
scan=prev.scan
prepare=prev.prepare
import sys, math
from itertools import combinations
from collections import Counter,defaultdict
from fractions import Fraction
sys.set_int_max_str_digits(0)

def frames123(V):
 frame=defaultdict(set)
 for w in V:
  for d in range(1,min(len(w)-3,4)+1):
   for i in range(len(w)-d+1):
    frame[w[:i],w[i+d:]].add(w[i:i+d])
 counts=Counter();pairs=Counter()
 for values in frame.values():
  counts.update(values)
  for x in values:
   if len(x)==1:
    for y in values:
     if x not in y:pairs[x,y]+=1
 return len(frame),len(counts),[[x,y,counts[x],counts[y],m]for (x,y),m in sorted(pairs.items())]
def pre123(r):
 assert fp(prepare(r)[1])=='0628ea188255067b2b49663f90ddb6325551da689e8708ee8430c0b78c515bcc'
 tasks={};pre={}
 for v in tags:
  rows=scan(r[v])[0]
  for d in (0,1):
   key=v+str(d)
   V={w for f,_,ws in rows if paper120(f)%2==d for w in ws if w is not None}
   ys,order=anchors120([row for row in rows if paper120(row[0])%2!=d])
   A=[[*k,ys[k][0]] for k in order if len(ys[k])==1 and ys[k][0]is not None and ys[k][0]not in V]
   N,s,M=frames123(V)
   tasks[key]=(A,N,M)
   pre[key]=[len(V),len(A),len({a[4]for a in A}),len({paper120(a[0])for a in A}),fp(sorted(V)),fp(A),N,s,len(M),sum(len(z[1])>1 for z in M),fp(M)]
 return tasks,pre
def hyper123(N,a,b,m):
 a,b=max(a,b),min(a,b)
 j=max(0,a+b-N)
 assert j<=m<=b<=a<=N
 if m==j:return Fraction(1)
 den=math.comb(N,b);z=math.comb(a,j)*math.comb(N-a,b-j);below=z
 for i in range(j,m-1):
  z,r=divmod(z*(a-i)*(b-i),(i+1)*(N-a-b+i+1))
  assert r==0
  below+=z
 assert 0<=below<den
 return Fraction(den-below,den)
def rules123(N,M):
 reg=[{} for _ in range(4)];storep=[];g=defaultdict(list)
 for x,y,a,b,m in M:
  p=hyper123(N,a,b,m)
  g[x].append((p,y,a,b,m))
  storep.append([x,y,str(p.numerator),str(p.denominator)])
 for x,v in g.items():
  ext=[q for q in v if len(q[1])>=2]
  if not ext:continue
  for j,vs in ((0,v),(2,ext)):
   p,y,a,b,m=min(vs)
   if len(y)>1 and sum(q[0]==p for q in vs)==1 and m>=3 and 10*m>=a and N*m>=4*a*b:
    reg[j][x]=y
    reg[j+1][x]=min((-q[3],q[1])for q in ext)[1]
 return reg,fp(storep)
def swap123(w,r):
 idx=[i for i,x in enumerate(w)if x in r]
 if len(idx)!=1:return w
 i=idx[0];return w[:i]+r[w[i]]+w[i+1:]
def train123(tasks):
 preds={};summary={}
 for k,(A,N,M) in tasks.items():
  reg,u=rules123(N,M)
  pred=[[swap123(z[4],r) for r in reg]for z in A]
  preds[k]=(pred,reg)
  summary[k]=[len(reg[0]),len(reg[2]),u,[fp(sorted(v.items())) for v in reg],fp(pred)]
 return preds,summary
def ref123(a,u,v):
 if not u or not v:return [3,None]
 if len(u)>1 or len(v)>1:return [4,None]
 x,y=u[0],v[0]
 if x is None or y is None:return [5,None]
 if x!=y:return [6,None]
 return [0 if x==a else 1 if len(x)>len(a)else 2,x]
def edit123(w,z):
 d=len(z)-len(w);ok=[]
 if 1<=d<=3:
  for i,x in enumerate(w):
   if w[:i]==z[:i]and w[i+1:]==z[i+1+d:]:
    ok.append((x,z[i:i+1+d]))
 return ok
def poss123(A,Y,M):
 m={(x,y):a for x,y,_,_,a in M}
 scores=[0]*5;choice=[defaultdict(Counter)for _ in range(2)]
 for (*_,w),(r,z)in zip(A,Y,strict=True):
  if r!=1 or len(z)-len(w)>3:continue
  scores[0]+=1
  edits=edit123(w,z)
  if not edits: continue
  scores[1]+=1
  allowed=[(x,y)for x,y in edits if x not in y]
  if not allowed:continue
  (x,y),=allowed
  scores[2]+=1
  choice[0][x][y]+=1
  if (x,y) in m:
   scores[3]+=1
   if m[x,y]>=3:
    scores[4]+=1
    choice[1][x][y]+=1
 return scores+[sum(max(c.values())for c in h.values()) for h in choice]
def branch123(A,Y,pred,reg,j):
 c=w=b=0;net=Counter();changed=set();right=set()
 for a,(r,z),ps in zip(A,Y,pred,strict=True):
  if r>2:continue
  f=paper120(a[0]);q=a[4];y=ps[j];net[f]+=0
  if q==y:continue
  changed.add(f)
  if z==y:
   assert r==1
   x,=(x for x in q if x in reg[j]);right.add(x)
   c+=1;net[f]+=1
  else:
   w+=1;b+=int(r==0)
   net[f]-=int(r==0)
 s=sum(v>0 for v in net.values());d=sum(v!=0 for v in net.values())
 assert sum(net.values())==c-b
 return [c,w,b,c-b,len(right),len(changed),s,d,sum(math.comb(d,h)for h in range(s,d+1)),1<<d,c-b-max(net.values(),default=0),fp(sorted(net.items()))]
def gate123(n1,nc,nr,a,b):
 return [n1>=50,nc>=30,nr>=2,a[0]>=10 and a[0]>=a[1],5*a[0]>=nc,a[3]>b[3],a[10]>0,a[7]>=12 and 200*a[8]<=a[9]]
def score123(r,tasks,pr):
 index={v:anchors120(scan(r[v])[0])[0]for v in tags}
 out={}
 for k,(A,N,M) in tasks.items():
  pred,reg=pr[k]
  u,v=[index[e]for e in tags if e!=k[:-1]]
  Y=[ref123(w,u.get(tuple(t)),v.get(tuple(t)))for *t,w in A]
  counts=Counter(q[0]for q in Y)
  poss=poss123(A,Y,M)
  scores=[branch123(A,Y,pred,reg,j)for j in range(4)]
  out[k]=[[counts[j]for j in range(7)],fp(Y),poss,scores,[gate123(counts[1],poss[2],len(reg[j]),scores[j],scores[j+1])for j in (0,2)]]
 return out
def toy123():
 n=0
 for N in range(1,10):
  for a in range(N+1):
   for b in range(N+1):
    cnt=Counter(sum(i<a for i in g)for g in combinations(range(N),b))
    for m in sorted(cnt):
     assert hyper123(N,a,b,m)==Fraction(sum(c for i,c in cnt.items()if i>=m),sum(cnt.values()))
     n+=1
 x=frames123({'abcz','abcpq','abck','abc','pqabc'})
 assert ['z','pq',1,2,1]in x[2]
 assert rules123(100,[['x','aa',6,4,4],['x','bb',6,4,4]])[0]==[{}]*4
 assert rules123(100,[['x','a',6,6,6],['x','bc',6,4,4]])[0]==[{}, {},{'x':'bc'},{'x':'bc'}]
 reg,_=rules123(100,[['x','aa',6,4,4],['x','bc',6,9,1]])
 assert reg==[{'x':'aa'},{'x':'bc'}]*2
 assert swap123('xx',reg[0])=='xx'and swap123('',{})==''
 assert [ref123('x',u,v)[0]for u,v in ((['x'],['x']),(['aa'],['aa']),(['y'],['y']),(None,['y','z']),([None],['y','z']),([None],['y']),(['z'],['y']))]==list(range(7))
 assert edit123('xx','xxx')==[('x','xx'),('x','xx')]
 A=[['f1r',1,0,0,'x'],['f2v',2,1,1,'yx']]
 Y=[[1,'aa'],[0,'yx']];pred=[[swap123(a[4],r)for r in reg]for a in A]
 assert poss123(A,Y,[['x','aa',6,4,4]])==[1]*7
 assert branch123(A,Y,pred,reg,0)[:-1]==[1,1,1,0,1,2,1,2,3,4,-1]
 assert branch123([],[],[],reg,0)[:-1]==[0,0,0,0,0,0,0,0,1,1,0]
 return [n,7,2]

def audit123(p,t,s):
 assert set(p)==set(t)==set(s)=={v+i for v in tags for i in '01'}
 for k,rec in p.items():
  n,r,w,f,x,y,N,tt,m,ext,q=rec
  assert r>=w>0 and r>=f>0 and 0<=ext<=m and n>0 and N>0 and tt>0
  h,g,ps,vs,pr=t[k]
  assert len(vs)==4 and 0<=h<=g<=tt
  cnt,sh,z,score,checks=s[k]
  assert sum(cnt)==r and len(cnt)==7 and len(score)==4 and len(checks)==2
  a,b,c,d,e,up,up3=z
  assert cnt[1]>=a>=b>=c>=d>=e>=up3>=0 and c>=up>=up3
  assert all(len(u)==64 for u in (x,y,q,ps,*vs,pr,sh))
  for j,row in enumerate(score):
   C,W,B,J,nx,nf,npos,sig,pn,pd,rem,dh=row
   assert 0<=C<=up and 0<=B<=min(W,cnt[0])and J==C-B
   assert C+W<=sum(cnt[:3])and 0<=nx<=C and 0<=npos<=sig<=nf<=f
   assert pd==1<<sig and pn==sum(math.comb(sig,v)for v in range(npos,sig+1))
   assert len(dh)==64
   if not j%2:
    assert C<=up3 and C+W==sum(score[j+1][:2]) and B==score[j+1][2]
    assert checks[j//2]==gate123(cnt[1],c,[h,g][j//2],row,score[j+1])
def main():
 assert toy123()==[714,7,2]
 if sys.argv[1:]==['--toys']:
  print('Frame, substitution, hypergeometric, tie and reference checks passed.');return
 p,t,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit123(p,t,s)
 if sys.argv[1:]==['--aggregates']:
  print('Aggregate checks passed.');return
 assert len(sys.argv)==2,'argument: IVTFF_DIR, --toys or --aggregates'
 raw={v:(Path(sys.argv[1])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 a,p0=pre123(raw)
 assert p==p0 and pre123(raw)==(a,p)
 pr,t0=train123(a)
 assert t==t0 and pre123(raw)==(a,p)
 assert train123(a)==(pr,t)
 assert score123(raw,a,pr)==s
 print('All frame, predictor and response records agree.')
if __name__=='__main__':main()

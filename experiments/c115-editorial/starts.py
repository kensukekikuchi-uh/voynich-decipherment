"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c111-c113-assignment/coverage.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="7b431362204fe25e27f52fc87e29169f89c26fa7f4c83c2a61dafc603fdbf386"
spec=importlib.util.spec_from_file_location("_verified115",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
tags=prev.tags
pre113=prev.pre113
check113=prev.check113
edges111=prev.edges111
bits111=prev.bits111
cardinal113=prev.cardinal113
improve113=prev.improve113
subsets=prev.subsets
splitG=prev.splitG
extract=prev.prev.extract
blocks=prev.prev.blocks

# C115-E. Keep the C113 exact number of matches, maximize editorial starts kept.
def starts115(body):
 # Deliberately cross-check two ways to project tags onto P0.
 use=[]
 for source,c in [('ZL','Z'),('IT','I')]:
  first=set((p,L[0]) for p,L in blocks(c,body[source],body,'0'))
  alt=set();pending=live=False;page=None
  for (p,k),(mode,begin,end,*_) in body[source].items():
   if begin:
    assert not live and begin==1
    pending=live=True;page=p
   assert live and page==p
   if pending and mode.endswith('P0'):
    alt.add((p,k));pending=False
   if end:
    assert end==1
    live=pending=False
  assert not live and first==alt
  use.append(first)
 return [*use,use[0]&use[1]]

def pre115(raw,prior):
 X,entries,strings,old=pre113(raw,prior)
 assert fp(old)=='1c8f2342704d1f013ad073be38e6537a024c4860e9a697d98eaa7f8927caa064'
 body=extract(raw[1]);sets=starts115(body);counts=list(map(len,sets));assert counts[:2]==[283,283]
 inp={};keys={}
 for v in tags:
  addresses=[a for a,t in body[v].items()if t[0].endswith('P0')]
  assert len(set(addresses))==len(addresses)==sum(old[1][v])
  line=[[int(a in B)for B in sets]for a in addresses]
  assert all(f[2]==f[0]*f[1]for f in line)
  Q=[c[2]for c in line]
  J={sum(old[1][v][:i])for i in range(23)}
  assert J=={i for i,z in enumerate(addresses)if i==0 or addresses[i-1][0]!=z[0]}
  inp[v]=Q
  keys[v]=[*(sum(t)for t in zip(*line)),sum(Q[i]for i in J),fp(line)]
 return X,entries,strings,inp,[fp(old),counts,keys]

def price115(L,M,N,K,H,Q,scale=10**9):
 # Solve for prices. The LP's fractional row choices are only search hints.
 import numpy as np
 from scipy.optimize import linprog
 from scipy.sparse import coo_matrix
 E=list(edges111(L));assert len(E)==len(M) and len(Q)==sum(L)
 g=K;off=K+2
 masks=sorted(set(M)-{0})
 rid={m:off+sum(L)+1+j for j,m in enumerate(masks)}
 bounds=[(0,None)]*K+[(0,10000),(-50000,50000),(0,0)]+[(None,None)]*sum(L)+[(0,None)]*len(masks)
 cost=np.zeros(len(bounds));cost[:K]=1;cost[g]=-H;cost[g+1]=N;cost[off+sum(L)]=1
 rr=[];cc=[];vv=[];rhs=[]
 def put(row,val=0):
  for j,w in row:rr.append(len(rhs));cc.append(j);vv.append(w)
  rhs.append(val)
 for j in range(K):put([(j,1),(g,-1)])
 for m,u in rid.items():
  for j in bits111(m):put([(j,-1),(g,1),(u,-1)])
 for (a,b),m in zip(E,M):
  row=[(off+a,1),(off+b,-1),(g+1,-1)]
  if m:row.append((rid[m],1))
  put(row,-Q[a])
 A=coo_matrix((np.array(vv,dtype=float),(rr,cc)),shape=(len(rhs),len(bounds))).tocsr()
 res=linprog(cost,A_ub=A,b_ub=rhs,bounds=bounds,method='highs-ds')
 if not res.success:return (scale,0,[0]*K,0),[0.0]*len(E)
 d=scale;z=max(0,round(d*float(res.x[g])));t=round(d*float(res.x[g+1]))
 p=[min(z,max(0,round(d*float(a))))for a in res.x[:K]]
 h=[max(0,min(1,-float(t)))for t in res.ineqlin.marginals[-len(E):]]
 return (d,z,p,t),h

def upper115(L,M,N,K,H,Q,d,z,p,t):
 assert d>0 and z>=0 and len(p)==K and all(type(i)==int and 0<=i<=z for i in p)
 assert len(Q)==sum(L) and all(q in (0,1)for q in Q)
 assert all(0<=m<1<<K for m in M)
 weights={m:z-min((p[j]for j in bits111(m)),default=z)for m in set(M)}
 for m,w in weights.items():
  assert w==max((z-x for j,x in enumerate(p)if m>>j&1),default=0)
 E=list(edges111(L));assert len(E)==len(M)
 R=[Q[a]*d+weights[m]for (a,b),m in zip(E,M)]
 Z=[];slack=[];ix=off=0
 for n in L:
  edges=list(edges111([n]))
  lo=-(d+z+abs(t)+1)*(n+2)
  f=[0]+[lo]*n;h=[lo]*n+[0]
  for i,(a,b)in enumerate(edges):
   f[b]=max(f[b],f[a]+R[ix+i]-t)
  j=ix+len(edges)
  for a in range(n-1,-1,-1):
   j-=min(7,n-a)
   h[a]=d*Q[off+a]-t+max(h[a+b+1]+weights[M[j+b]]for b in range(min(7,n-a)))
  assert j==ix and f[n]==h[0]and min(f+h)>lo
  for i,(a,b)in enumerate(edges):slack.append(f[n]-f[a]-R[ix+i]+t-h[b])
  ix+=len(edges);off+=n
  Z.append(f[n])
 assert min(slack)>=0 and ix==len(E)
 B=sum(p)+N*t+sum(Z)-H*z;U=min(sum(Q),B//d)
 return [H,sum(Q),d,z,sum(p),t,sum(Z),B,U],[fp(p),fp(R),fp(Z)],slack

def construct115(L,M,N,K,H,Q,cert,hints,known=()):
 import numpy as np
 from scipy.optimize import milp,LinearConstraint,Bounds
 from scipy.sparse import coo_matrix
 E=list(edges111(L));A=np.array([Q[a]for a,b in E],dtype=int)
 row,dig,sl=cert;d=row[2];B,U=row[-2:]
 hall=[];seen=set()
 def add(S):
  if S in seen or S.bit_count()<=K-H:return
  seen.add(S)
  hall.append(([i for i,m in enumerate(M)if m&S],S.bit_count()-(K-H)))
 add((1<<K)-1)
 for s in known:add(s)
 def check(take):
  if len(take)!=N:return None
  x=0
  for i in take:
   if E[i][0]!=x:return None
   x=E[i][1]
  if x!=sum(L):return None
  mat,paths=cardinal113([M[i]for i in take],K)
  if N-len(paths)<H:
   for s in improve113(M,K,N-H,paths):add(s)
   return None
  assert N-len(paths)==H
  return list(zip(take,mat))
 first=check([i for i,x in enumerate(hints)if x>.5])
 if first is not None and sum(A[i]for i,j in first)==U:return first,0
 cell=[[]for _ in range(sum(L))]
 for i,(a,b)in enumerate(E):
  for j in range(a,b):cell[j].append(i)
 aux=0
 # Seek a cover near support of the fractional solution, then relax this preference.
 for penalty,only,steps in [(0,True,12),(0,False,28),(1,False,12),(U,False,8)]:
  goal=max(0,U-penalty)
  eligible=np.array([int(s<=B-d*goal and (not only or h>1e-8))for h,s in zip(hints,sl)],dtype=float)
  if eligible.sum()<N:continue
  c=-np.array([round(y*10000)+m.bit_count()for y,m in zip(hints,M)],dtype=float)
  if penalty:c-=A*10**7
  for _ in range(steps):
   rhs=[];hi=[];rr=[];cc=[]
   def put(ids,val,top=np.inf):
    rr.extend([len(rhs)]*len(ids));cc.extend(ids);rhs.append(val);hi.append(top)
   for w in cell:put(w,1,1)
   put(range(len(E)),N,N)
   put(np.flatnonzero(A).tolist(),goal)
   for w,u in hall:put(w,u)
   W=coo_matrix((np.ones(len(rr)),(rr,cc)),shape=(len(rhs),len(E))).tocsc()
   sol=milp(c,integrality=np.ones(len(E),dtype=np.uint8),bounds=Bounds(0,eligible),
            constraints=LinearConstraint(W,np.array(rhs),np.array(hi)),
            options={'node_limit':10000,'mip_rel_gap':0.001})
   aux+=1
   if sol.x is None:break
   before=len(hall)
   choice=check(np.flatnonzero(sol.x>.5).tolist())
   if choice is not None:
    q=sum(A[i]for i,j in choice)
    assert goal<=q<=U
    return choice,aux
   if len(hall)==before:break
 return first,aux

def score115(X,entries,strings,inp,pre):
 out={};calls=0
 known=subsets([splitG(s)for s in entries])
 for key,(L,M)in sorted(X.items()):
  v=key[2:4];mode=key[4];A=inp[v];K=len(entries);N=330;H=329 if key=='W1ITV18'else 330
  a=(L,M,N,K,H,A)
  prices,hints=price115(*a)
  cert=upper115(*a,*prices)
  top,dig,slack=cert;U=top[-1]
  picks,n=construct115(*a,cert,hints,known)
  calls+=n
  lower=-1;proof=None
  if picks is not None:
   q=check113(picks,M,L,entries,strings[v],N,H,mode)
   assert q[1]==H;proof=q[3];E=list(edges111(L))
   lower=sum(A[E[i][0]]for i,j in picks)
   starts={E[i][0]for i,j in picks}
   assert len(starts)==N and lower==sum(a for j,a in enumerate(A)if j in starts)
  assert -1<=lower<=U<=sum(A)and U>=0
  out[key]=top+[lower,sum(A)-U,sum(A)-lower if lower>=0 else -1,lower==U,U<sum(A),*dig,proof]
 assert calls<=360 and len(out)==6
 return out


def toys115():
 # The first tagged locus may be Pc, not P0. Remove paragraphs without P0.
 def make(pattern):
  return {('toy',j):('xP'+c,int('s'in flags),int('e'in flags),'','')
          for j,c,flags in pattern}
 b={'ZL':make([(1,'c','s'),(2,'0','e'),(3,'r','se'),(4,'0','se')]),
    'IT':make([(2,'0','se'),(3,'0','s'),(4,'0','e')])}
 assert starts115(b)==[{('toy',2),('toy',4)},{('toy',2),('toy',3)},{('toy',2)}]
 rng=random.Random(115)
 rounds=plans=full=0
 for j in range(42):
  L=[[1,2],[3],[2,2],[2],[1,1,2],[3,2]][j%6]
  E=list(edges111(L));K=3;Q=[rng.randrange(2)for _ in range(sum(L))]
  M=[rng.randrange(2**K)for _ in E]
  if j==0:M=[0]*len(E);Q=[0]*sum(L)
  if j==1:M=[1]*len(E)
  N=rng.randint(len(L),min(sum(L),K))
  if j==1:N=2
  true={}
  def walk(x,y,used,t):
   nonlocal plans
   if y==N:
    if x==sum(L):
     true[used.bit_count()]=max(t,true.get(used.bit_count(),-1));plans+=1
    return
   for (a,b),m in zip(E,M):
    if a!=x:continue
    walk(b,y+1,used,t+Q[a])
    for p in bits111(m&~used):walk(b,y+1,used|(1<<p),t+Q[a])
  walk(0,0,0,0)
  H=max(true);opt=true[H]
  if j==1:assert H==1
  a=(L,M,N,K,H,Q)
  for d in (1,3):
   for z in (0,1,2):
    p=[rng.randint(0,z)for _ in range(K)]
    for t in (-3,-1,0,1,4):
     prof=upper115(*a,d,z,p,t)
     assert prof[0][-1]>=opt
     rounds+=1
  xy,hints=price115(*a)
  cert=upper115(*a,*xy)
  assert cert[0][-1]>=opt
  for h in (hints,[0.0]*len(E)):
   picks,calls=construct115(*a,cert,h)
   assert picks is not None and sum(Q[E[i][0]]for i,j in picks)==opt
   assert len({j for i,j in picks if j>=0})==H
   assert all(j<0 or M[i]>>j&1 for i,j in picks)
   full+=1
 return [rounds,plans,full]

def audit115(data,pre):
 assert sorted(data)==sorted('W1'+v+m+'18'for v in tags for m in 'VU')
 for k,r in data.items():
  H,q,d,z,sp,t,J,B,U,L,ml,mh,eq,strict,*h=r
  assert H==(329 if k=='W1ITV18'else 330) and q==pre[2][k[2:4]][2]
  assert d>=10**6 and 0<=sp<=359*z and B==sp+330*t+J-H*z
  assert U==min(q,B//d)and -1<=L<=U and U>=0
  assert ml==q-U and mh==(q-L if L>=0 else -1)
  assert (eq,strict)==(L==U,U<q)
  assert (h[-1] is None)==(L<0)and all(len(x)==64 for x in h if x is not None)

def compare115(a,b):
 for k,r in a.items():
  s=b[k]
  assert max(r[9],s[9])<=min(r[8],s[8])
  assert r[12:14]==s[12:14]

def main():
 assert toys115()==[1260,353,84]
 if sys.argv[1:]==['--toys']:
  print('Editorial starts and assignment toys passed.');return
 p,a,b,c=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 for out in (a,b,c):audit115(out,p)
 compare115(a,b)
 assert all(a[k][8]==a[k][9]==b[k][8]==b[k][9] for k in a)
 assert [k for k,v in c.items()if v[12]]==['W1ZLU18']
 assert all(c[k][9]<=v[9]<=c[k][8]for k,v in a.items())
 if sys.argv[1:]==['--aggregates']:
  print('Stored arithmetic and cross-checks passed.');return
 assert len(sys.argv)==3,'arguments: HTML_PATH IVTFF_DIR or --toys, --aggregates'
 prior=(prev.src.parent/'expected-b.jsonl').read_bytes()
 assert hashlib.sha256(prior).hexdigest()=='5ca314e1fdea95970ffbc62301b739ee26747bdf37879a4b39d858edd17ec16c'
 prior={k:v[0]for k,v in json.loads(prior.splitlines()[1]).items()if k.startswith('W1')and k.endswith('18')}
 raw=prev.prev.source();args=pre115(raw,prior)
 assert pre115(raw,prior)==args and args[-1]==p
 fresh=score115(*args);audit115(fresh,p)
 for out in (a,b):compare115(fresh,out)
 for k,r in fresh.items():print(k,'kept',r[9],'upper',r[8],'same primary row',r==a[k])
if __name__=='__main__':main()

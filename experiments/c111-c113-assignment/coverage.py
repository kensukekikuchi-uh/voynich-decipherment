"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c102-capacity/capacity.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="0aeabe49ff4ef287393738afa07c06167515ad8ce6029879dbebe9b59ed9797e"
spec=importlib.util.spec_from_file_location("_verified111",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
prep=prev.prep
prep102B=prev.prep102B
splitG=prev.splitG
subsets=prev.subsets
valid_blocks=prev.valid_blocks
bseg=prev.bseg
tags=prev.tags
# Bound the number of distinct entries assignable on one partition.
def bits111(m):
 while m:
  b=m&-m
  yield b.bit_length()-1
  m^=b
def inp111(raw,prior):
 gs,book,p=prep102B(raw)
 assert fp(p)=='24cebeb32c6b75806f079d6e6e721520dee6d2b07892a21c2615e88628e33a9a'
 g=gs['W1'];K=len(g);assert K==359
 solve=valid_blocks(g,1,8)
 L={v:[len(page)for _,page in pp]for v,pp in book.items()}
 assert all(len(z)==23 and min(z)>=1 and sum((i+6)//7 for i in z)<=330<=sum(z)for z in L.values())
 X={};sig={}
 for v,pp in book.items():
  for z in 'VU':
   k='W1'+v+z+'18';m=(1<<K)-1
   M=[m if z=='U'and '#'in s else solve(s)for _,page in pp for i,j,s in bseg(page)]
   assert fp(M)==prior[k] and all(0<=q<=m for q in M)
   sig[k]=[fp(M),len(M),sum(bool(u)for u in M),len(set(M)),sum(u.bit_count()for u in M)]
   X[k]=L[v],M
 assert set(sig)==set(prior) and len(sig)==6
 return X,[fp(p),L,sig]

def edges111(L):
 # Graph vertices are line offsets. Each face ends at the next face's start.
 off=0
 for n in L:
  for a in range(n):
   for b in range(a+1,min(n,a+7)+1):
    yield off+a,off+b
  off+=n

def envelope111(L,M,N,D,p,t):
 assert D>0 and type(t)==int and all(type(x)==int and 0<=x<=D for x in p)
 assert all(0<=q<1<<len(p)for q in M)
 # Two exact ways of recovering rewards.
 R={u:max((D-p[j]for j in bits111(u)),default=0)for u in set(M)}
 for u,r in R.items():
  assert r==D-min((x for j,x in enumerate(p)if u>>j&1),default=D)
 scores=[R[u]for u in M]
 V=[];k=0
 for n in L:
  e=list(edges111([n]));weights=[(a,b,scores[k+j]-t)for j,(a,b)in enumerate(e)]
  k+=len(e)
  low=-((n+1)*(D+abs(t))+1)
  f=[0]+[low]*n
  for a,b,w in weights:f[b]=max(f[b],f[a]+w)
  # Independent backward Bellman recurrence by local row offsets.
  v=[0]*(n+1);q=k
  for a in range(n-1,-1,-1):
   s=min(7,n-a);q-=s
   v[a]=max(v[a+j+1]+R[M[q+j]]-t for j in range(s))
  assert q==k-len(e) and f[n]==v[0] and min(f)>low
  assert all(x+y<=f[n]for x,y in zip(f,v))
  V.append(f[n])
 assert k==len(M)
 z=sum(V);U=sum(p)+N*t+z
 out=min(N,U//D)
 return [D,sum(p),t,z,U,out,N-out,fp(p),fp(scores),fp(V)]

def search111(L,M,K,N,D=10**9):
 # One reduced-reward variable per nonempty mask. No per-entry alignment data retained.
 import numpy as np
 from scipy.optimize import linprog
 from scipy.sparse import coo_matrix
 assert D>=10**6 and sum((i+6)//7 for i in L)<=N<=sum(L)
 masks=sorted(set(M)-{0})
 tid=K;offset=K+1
 rid={u:j+offset+sum(L)+1 for j,u in enumerate(masks)}
 bounds=[(0,1)]*K+[(-5000,5000),(0,0)]+[(None,None)]*sum(L)+[(0,1)]*len(masks)
 cost=np.zeros(len(bounds));cost[:K]=1;cost[tid]=N;cost[offset+sum(L)]=1
 rr=[];cc=[];xx=[];rhs=[]
 def restrict(terms,target):
  for j,w in terms:rr.append(len(rhs));cc.append(j);xx.append(w)
  rhs.append(target)
 for u,j in rid.items():
  for a in bits111(u):restrict([(a,-1),(j,-1)],-1)
 for (a,b),u in zip(edges111(L),M,strict=True):
  row=[(offset+a,1),(offset+b,-1),(tid,-1)]
  if u:row.append((rid[u],1))
  restrict(row,0)
 A=coo_matrix((xx,(rr,cc)),shape=(len(rhs),len(cost))).tocsr()
 z=linprog(cost,A_ub=A,b_ub=rhs,bounds=bounds,method='highs-ds')
 if not z.success:
  return envelope111(L,M,N,D,[0]*K,1*D)
 p=[max(0,min(D,round(float(a)*D)))for a in z.x[:K]]
 t=round(float(z.x[tid])*D)
 return envelope111(L,M,N,D,p,t)

def score111(X):
 return {k:search111(L,M,359,330)for k,(L,M)in sorted(X.items())}

def toys111():
 # Enumerate full cuts including the empty assignment, then all injective choices.
 rng=random.Random(111)
 def enum(L,M,K):
  ed=list(edges111(L));n=sum(L);buckets=[[]for i in range(n)]
  for (a,b),u in zip(ed,M,strict=True):buckets[a].append((b,u))
  counts=Counter()
  def step(i,taken,m):
   if i==n:
    counts[m,taken.bit_count()]+=1;return
   for j,u in buckets[i]:
    step(j,taken,m+1)
    for a in bits111(u&~taken):step(j,taken|(1<<a),m+1)
  step(0,0,0)
  return counts
 examples=[([2,1],[1,1,1,1],2),([2,2],[1,0,0,3,2,3],2),([1,2],[0]*4,2),([1,2],[3,1,1,3],2),([9],[1 for _ in edges111([9])],1)]
 for j in range(42):
  L=[rng.randrange(1,4),rng.randrange(1,4)]
  K=rng.randrange(1,4)
  examples.append((L,[rng.randrange(1<<K)for _ in edges111(L)],K))
 qty=0;cases=0;infeasible=0
 for j,(L,M,K)in enumerate(examples):
  hist=enum(L,M,K);qty+=sum(hist.values())
  for N in range(1,sum(L)+2):
   valid=[u for k,u in hist if k==N]
   if not valid:
    assert not sum((x+6)//7 for x in L)<=N<=sum(L)
    infeasible+=1;continue
   optimum=max(valid)
   if j==0:assert optimum==1<N
   if j==2:assert optimum==0
   for D in (1,2,5):
    for p in product(range(D+1),repeat=K):
     for t in (-2*D,0,1,D,3*D):
      e=envelope111(L,M,N,D,list(p),t)
      assert e[4]>=D*optimum and e[5]>=optimum
      cases+=1
   row=search111(L,M,K,N)
   assert row[5]>=optimum
   if j==0:assert row[5]==1
   if j==2:assert row[5]==0
 return [len(examples),qty,cases,infeasible]
# C113-I: seek actual cuts and distinct source indices under C111.
import math
from functools import lru_cache
def direct113(src,s,mode):
 if mode=='U' and '#'in s:return True
 widths=tuple(map(len,src.split('主治')))
 @lru_cache(None)
 def yes(i,start):
  lo=start+widths[i];hi=start+8*widths[i]
  if i+1==len(widths):return lo<=len(s)<=hi
  for marker in ('daiin','dair','laiin'):
   u=s.find(marker,lo)
   while 0<=u<=hi:
    if yes(i+1,u+len(marker)):return True
    u=s.find(marker,u+1)
  return False
 return yes(0,0)
def cardinal113(masks,K):
 # Bipartite matching by augmenting paths, and alternating sets at a maximum.
 R=[-1]*K
 left=[list(bits111(m))for m in masks]
 def grow(i):
  for j in left[i]:
   if not mark[j]:
    mark[j]=True
    if R[j]<0 or grow(R[j]):
     R[j]=i;return True
  return False
 for i in sorted(range(len(masks)),key=lambda i:(len(left[i]),i)):
  mark=[False]*K;grow(i)
 mat=[-1]*len(masks)
 for j,i in enumerate(R):
  if i>=0:assert mat[i]<0;mat[i]=j
 def expand(i):
  q=[i];seen=set()
  for x in q:
   for j in left[x]:
    assert R[j]>=0
    if j not in seen:seen.add(j);q.append(R[j])
  return sum(1<<j for j in seen)
 paths=[expand(i)for i,a in enumerate(mat)if a<0]
 reached=0
 for y in paths:reached|=y
 assert all(0<=m<1<<K for m in masks)
 # Matching lower bound = Hall upper bound on this one set of cuts.
 assert len(mat)-len(paths)==reached.bit_count()+sum(bool(v&~reached)for v in masks)
 return mat,paths

def improve113(M,K,missing,paths):
 universe=(1<<K)-1
 cuts=[]
 for seq in (paths,list(reversed(paths)),sorted(paths,key=int.bit_count)):
  z=0
  for j,a in enumerate(seq,1):
   z|=a
   if j>missing:cuts.append(universe^z)
 if not missing:
  cuts.extend(universe^x for x in paths)
 return list(dict.fromkeys(cuts))

def seek113(L,M,K,N,target,known=(),budget=24):
 import numpy as np
 from scipy.optimize import milp,Bounds,LinearConstraint
 from scipy.sparse import coo_matrix
 P=list(edges111(L));E=len(P);S=sum(L)
 assert len(M)==E and 0<target<=min(K,N) and budget>=1
 # Master: one cover of every row and a fixed total number of intervals.
 # Demand Hall cuts for selected source subsets only; check each answer in full.
 hr=[];hc=[];hv=[];lb=[];ub=[]
 def add(ix,left,right):
  r=len(lb)
  for i in ix:hr.append(r);hc.append(i);hv.append(1.0)
  lb.append(left);ub.append(right)
 byrow=[[]for _ in range(S)]
 for i,(a,b)in enumerate(P):
  for j in range(a,b):byrow[j].append(i)
 for row in byrow:add(row,1,1)
 add(range(E),N,N)
 used=set();miss=K-target
 def cut(subset):
  if subset.bit_count()<=miss or subset in used:return
  assert 0<subset<1<<K
  used.add(subset)
  add((i for i,m in enumerate(M)if m&subset),subset.bit_count()-miss,np.inf)
 cut((1<<K)-1)
 for u in known:cut(u)
 # Prefer broad support, with extra weight for source entries that are hard to place.
 cnt=[0]*K
 for m in M:
  for j in bits111(m):cnt[j]+=1
 wt=[(1000000//max(1,x)) for x in cnt]
 scores={m:-math.isqrt(100*sum(wt[j]for j in bits111(m)))for m in sorted(set(M))}
 c=np.array([scores[m] for m in M],dtype=float)
 best=-1;chosen=None;status=[]
 for step in range(budget):
  A=coo_matrix((hv,(hr,hc)),shape=(len(lb),E)).tocsc()
  sol=milp(c,integrality=np.ones(E,dtype='uint8'),bounds=Bounds(0,1),
           constraints=LinearConstraint(A,np.array(lb),np.array(ub)),
           options={'node_limit':10000,'mip_rel_gap':0.02})
  if sol.x is None:status.append([sol.status,None]);break
  take=np.flatnonzero(sol.x>0.5).tolist()
  assert len(take)==N and all(0<=i<E for i in take)
  head=0
  for i in take:assert P[i][0]==head;head=P[i][1]
  assert head==S
  mat,paths=cardinal113([M[i] for i in take],K)
  q=N-len(paths)
  status.append([sol.status,q])
  if q>best:chosen=list(zip(take,mat));best=q
  if q>=target:break
  before=len(used)
  for x in improve113(M,K,N-target,paths):cut(x)
  assert len(used)>before
 return chosen,status

def cliques113(picks,M):
 # Independent exchanges on disjoint subsets of the assigned intervals.
 adj={x:set() for x,(i,j)in enumerate(picks)if j>=0}
 for x in adj:
  i,a=picks[x]
  for y in adj:
   j,b=picks[y]
   if x!=y and M[i]>>b&1 and M[j]>>a&1:adj[x].add(y)
 rem=set(adj);blocks=[]
 while rem:
  v=max(rem,key=lambda t:(len(rem&adj[t]),-t))
  group=[v];opts=adj[v]&rem
  while opts:
   t=max(opts,key=lambda j:(len(opts&adj[j]),-j))
   group.append(t);opts&=adj[t]
  rem.difference_update(group)
  if len(group)>1:blocks.append(group)
 return blocks
def check113(chosen,M,L,entries,texts,N,target,mode):
 if chosen is None:return [target,-1,False,None,[],1,0,False]
 P=list(edges111(L));assert len(P)==len(M)==len(texts)
 seen=set();recs=[];start=0
 @lru_cache(None)
 def good(i,j):
  assert 0<=j<len(entries) and M[i]>>j&1
  assert direct113(entries[j],texts[i],mode)
  return True
 assert len(chosen)==N
 for i,j in chosen:
  assert 0<=i<len(P) and (j==-1 or j>=0)
  a,b=P[i]
  assert start==a and 1<=b-a<=7
  recs.append([a,b-a,j]);start=b
  if j>=0:
   assert j not in seen and good(i,j)
   seen.add(j)
 assert start==sum(L)
 q=len(seen);assert q<=target
 used=set();h=[]
 for block in cliques113(chosen,M):
  assert len(block)==len(set(block))>=2 and not used.intersection(block)
  used.update(block);h.append(len(block))
  for u,v in product(block,repeat=2):assert good(chosen[u][0],chosen[v][1])
 c=math.prod(math.factorial(t)for t in h)
 return [target,q,q==target,fp(recs),sorted(h,reverse=True),c,c.bit_length()-1,c>=2**32]
def pre113(raw,prior):
 X,pre=inp111(raw,prior)
 assert fp(pre)=='1c8f2342704d1f013ad073be38e6537a024c4860e9a697d98eaa7f8927caa064'
 gs,book,_=prep102B(raw)
 entries=[s for _,_,s in prep(raw[0])[0]['W1']]
 strings={v:[s for _,page in pp for _,_,s in bseg(page)]for v,pp in book.items()}
 return X,entries,strings,pre
def run113(X,entries,strings,pre):
 out={};aux={};gs=list(map(splitG,entries));K=len(entries);assert K==359
 known=subsets(gs)
 for v in tags:
  reusable=None
  for mode in 'VU':
   key='W1'+v+mode+'18'
   L,M=X[key];target=329 if key=='W1ITV18'else 330
   if reusable is not None:chosen=reusable;diag=[]
   else:chosen,diag=seek113(L,M,K,330,target,known)
   row=check113(chosen,M,L,entries,strings[v],330,target,mode)
   if row[1]==330:reusable=chosen
   out[key]=row;aux[key]=[len(diag),fp(diag)]
 assert sum(z[0]for z in aux.values())<=200
 return out,aux
def toys113():
 from itertools import permutations
 records=0;tests=0;rng=random.Random(113)
 sample=['','a','主治','a主治','主治a','aa主治a主治','主治主治','主治a主治']
 terms=['','x','x'*8,'x'*9,'daiin','dair','laiin','daiindair','dairxdair','dairlaiinx','x#daiin','dair#laiin','xxdaiinxlaiin','xxdaiindairxdair']
 solver=valid_blocks(list(map(splitG,sample)),1,8)
 for t in terms:
  for i,w in enumerate(sample):
   for mode in 'VU':
    assert direct113(w,t,mode)==(True if mode=='U' and '#'in t else bool(solver(t)>>i&1))
    tests+=1
 def parts(L):
  n=sum(L);e=list(edges111(L));adj=defaultdict(list)
  for i,(a,b)in enumerate(e):adj[a].append((b,i))
  def walk(a):
   if a==n:yield [];return
   for b,i in adj[a]:
    for q in walk(b):yield [i]+q
  return list(walk(0))
 ntest=0;fixed=0
 for idx in range(32):
  L=[2,1]if idx==0 else [3]if idx==1 else [rng.randint(1,3),rng.randint(1,2)]
  K=3;N=3 if idx==0 else 2 if idx==1 else rng.randint(2,min(3,sum(L)))
  M=[rng.randrange(1<<K) for _ in edges111(L)]
  if idx==0:M=[1,1,1,1]
  if idx==1:M=[1,2,1,0,1,1]
  top=[];choices=[]
  for row in parts(L):
   if len(row)!=N:continue
   V=[M[i]for i in row]
   opt=-1
   for mat in product(range(-1,K),repeat=N):
    records+=1
    sub=[i for i in mat if i>=0]
    if len(set(sub))!=len(sub)or any(j>=0 and not (m>>j&1)for j,m in zip(mat,V)):continue
    opt=max(opt,len(sub))
   a,p=cardinal113(V,K)
   assert N-len(p)==opt
   top.append(opt);choices.append(row)
  assert top
  if idx==0:assert max(top)==1
  if idx==1:assert sorted(top)==[1,2]
  goal=max(top)
  if not goal:continue
  c,d=seek113(L,M,K,N,goal,(),16)
  assert c is not None and sum(y>=0 for x,y in c)==goal
  ntest+=len(d)
  for group in cliques113(c,M):
   for perm in permutations(group):
    assert all(M[c[i][0]]>>c[j][1]&1 for i,j in zip(group,perm))
    fixed+=1
 x,d=seek113([3],[1,2,6,6,1,4],3,2,2,(),8)
 assert [q for t,q in d]==[1,2]
 M=[15]*4
 row=check113([(0,1),(2,0),(3,2)],M,[2,1],['a','b','b','c'],['x','xx','x','x'],3,3,'V')
 assert row[1]==3 and row[4]==[3] and row[5]==6
 return [records,tests,ntest,fixed]

def compare111(a,b):
 assert set(a)==set(b)
 for k,r in a.items():
  q=b[k]
  for w in (r,q):
   d,s,t,z,u,n,m,*_=w
   assert d>=10**6 and u==s+330*t+z and n==min(330,u//d)and 330-n==m
  assert r[5:7]==q[5:7] and 100*abs(r[4]*q[0]-q[4]*r[0])<=q[0]*r[0]
def compare113(fresh,old,upper):
 assert set(fresh)==set(old)==set(upper)
 for k,r in fresh.items():
  o=old[k]
  for a in (r,o):
   u,q,ok,sha,h,bits,b,gate=a
   assert upper[k][5]==u and q<=u and (q==u)==ok
   assert (sha is None)==(q<0)
   assert h==sorted(h,reverse=True) and all(i>1 for i in h)and sum(h)<=max(0,q)
   assert math.prod(math.factorial(i)for i in h)==bits
   assert b==bits.bit_length()-1 and gate==(b>=32)
  assert r[:3]==o[:3] and r[-1]==o[-1]
def main():
 assert toys111()==[47,3773,79325,94]
 q=toys113()
 assert q[:2]==[1968,224] and q[2]>=32 and q[3]>=0
 if sys.argv[1:]==['--toys']:
  print('C102, C111 and C113 toys passed.');return
 assert len(sys.argv)==3,'arguments: HTML_PATH IVTFF_DIR or --toys'
 prior=(src.parent/'expected-b.jsonl').read_bytes()
 assert hashlib.sha256(prior).hexdigest()=='5ca314e1fdea95970ffbc62301b739ee26747bdf37879a4b39d858edd17ec16c'
 prior={k:v[0]for k,v in json.loads(prior.splitlines()[1]).items()if k.startswith('W1')and k.endswith('18')}
 p,u,m,b=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 raw=prev.source()
 args=pre113(raw,prior)
 assert pre113(raw,prior)==args and args[-1]==p
 fresh=score111(args[0]);compare111(u,fresh)
 score,diagnostic=run113(*args)
 for older in (m,b):compare113(score,older,u)
 print('Six prices, fresh partitions, distinct assignments and multiplicity checks agree with registered gates.')
if __name__=='__main__':main()

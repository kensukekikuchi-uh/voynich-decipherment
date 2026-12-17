"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c107-budgets/necessary.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="1a2bb2ae3399d50709554e01215c9daf88978d398105265858c2f72c6caeedec"
spec=importlib.util.spec_from_file_location("_verified116",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
np=prev.np
tags=prev.tags
scan=prev.scan
prepare=prev.prepare
incidence=prev.incidence
formulate=prev.formulate
ser=prev.ser
fp=prev.fp

# C116-D constructive upper bounds. No dictionary or individual split leaves RAM.
import heapq
from collections import defaultdict
from functools import lru_cache
from scipy.optimize import linprog
rates116=[30,50,75,80,90,100]
lo116={'ZL':1875,'IT':2437,'RF':2611}
bad116=10**7

def sub116(w):
 return {w[i:j]for j in range(1,len(w)+1)for i in range(j)}

def pre116(raw):
 hist,old=prepare(raw)
 assert fp(old)=='0628ea188255067b2b49663f90ddb6325551da689e8708ee8430c0b78c515bcc'
 pre={};W={}
 for v in tags:
  rows,_=scan(raw[v]);n=[len(r[2])for r in rows]
  R=sum(bool(i)for i in n);N=sum(n);assert N-R==sum(max(0,i-1)for i in n)
  h=hist[v+'W'];W[v]=h
  chars=set(''.join(w for w,x in h))
  parts={''}
  for w,_ in h:parts.update(sub116(w))
  assert chars<=parts and len(chars)<156
  pre[v]=[N,R,N-R,sum(x for w,x in h),len(h),len(chars),max(len(w)for w,x in h),len(parts),fp(sorted(parts))]
  assert [N,*pre[v][3:5]]==old[v+'W'][1:4]
 return W,[fp(old),pre]

def tokens116(U,P,S):
 return U|{x+y for x in P for y in S if x or y}

def path116(w,T,blocked=frozenset(),extra=frozenset()):
 # Prefix costs with optional temporary dictionary updates.
 n=len(w);base=[0]+[bad116]*n;prev=[-1]*(n+1)
 for b in range(1,n+1):
  for a in range(b):
   if base[a]+1>=base[b]:continue
   t=w[a:b]
   if t in extra or t in T and t not in blocked:
    base[b]=base[a]+1;prev[b]=a
 j=n;path=[]
 if base[-1]<bad116:
  while j>0:
   assert 0<=prev[j]<j
   path.append(w[prev[j]:j]);j=prev[j]
  path.reverse()
 return base,path

def right116(w,T):
 n=len(w);rev=[bad116]*n+[0]
 for a in range(n-1,-1,-1):
  for b in range(a+1,n+1):
   if w[a:b]in T:rev[a]=min(rev[a],rev[b]+1)
 return rev

def fresh116(w,U,P,S):
 # Independent suffix DP without the product-set path lookup. Test every split.
 n=len(w);cost=[bad116]*n+[0];rec=[None]*n
 for a in range(n-1,-1,-1):
  for b in range(n,a,-1):
   if cost[b]+1>=cost[a]:continue
   if w[a:b]in U:rec[a]=(b,None)
   else:
    j=next((j for j in range(a,b+1)if w[a:j]in P and w[j:b]in S),None)
    if j is None:continue
    rec[a]=(b,j)
   cost[a]=cost[b]+1
 if cost[0]<bad116:
  seq=[];i=0
  while i<n:
   b,j=rec[i];assert i<b
   if j is None:assert w[i:b]in U;seq.append(w[i:b])
   else:
    assert i<=j<=b and w[i:j]in P and w[j:b]in S
    seq.append(w[i:j]+w[j:b])
   i=b
  assert ''.join(seq)==w and len(seq)==cost[0]
 return cost[0]

def verify116(h,d,B,base,L):
 U,P,S=d;assert ''not in U and all(len(a)<=B for a in d)
 assert all(re.fullmatch('[a-z]*',v)for a in d for v in a)
 T=tokens116(*d);assert T and ''not in T
 vals=[];cnt=Counter();C=D=0
 for w,n in h:
  a,p=path116(w,T);j=a[-1]
  assert 1<=j<=len(w)and len(p)==j and ''.join(p)==w
  assert all(v in T for v in p)
  assert fresh116(w,*d)==j
  C+=n*(j>1);D+=n*(j-1);cnt[j]+=n;vals.append([w,j])
 assert L<=C<=D and D==sum((i-1)*n for i,n in cnt.items())
 return [L,*map(len,d),''in P,''in S,len(T),C,D,[cnt[i]for i in range(1,max(cnt)+1)],
         [1000*L>q*(base+L)for q in rates116],[1000*D<=q*(base+D)for q in rates116],
         fp(list(map(sorted,d))),fp(vals)]

def propose116(h,B):
 # The earlier relaxation seeds a construction only. No floating-point proof.
 shape,inc=incidence(h)
 w,p,s,e=shape[:4];q,i,j=inc
 weight=np.asarray([n for x,n in h],dtype=float)
 rhs=np.concatenate([np.ones(w),np.zeros(2*e),np.full(3,B,dtype=float)])
 cost=-np.concatenate([weight,weight[q],np.zeros(p+s)])
 sol=linprog(cost,A_ub=formulate(shape,inc),b_ub=rhs,method='highs-ipm')
 front=sorted({v[:k]for v,n in h for k in range(len(v)+1)})
 tail=sorted({v[k:]for v,n in h for k in range(len(v)+1)})
 assert len(front)==p and len(tail)==s
 def top(x,vals):
  return set(sorted(vals,key=lambda w:(-x[w],w))[:B])
 if sol.success:
  X=sol.x[w+e:]
  return top(dict(zip(front,X[:p])),front),top(dict(zip(tail,X[p:])),tail)
 return set(front[:B]),set(tail[:B])

def freqs116(h,B,P,S):
 T=tokens116(set(),P,S)
 return set(w for n,w in sorted(((-n,w)for w,n in h if w not in T))[:B])

def greedy116(h,B,U,side,other):
 # Maximize full-word hits conditionally; use the best marginal coverage each step.
 cover=defaultdict(list);byword=defaultdict(list);gain=Counter()
 for w,n in h:
  if w in U:continue
  for j in range(len(w)+1):
   u,v=w[:j],w[j:]
   if side==2:u,v=v,u
   if v in other:
    cover[u].append((w,n));byword[w].append(u);gain[u]+=n
 pq=[(-n,t)for t,n in gain.items()];heapq.heapify(pq)
 seen=set();out=set()
 while pq and len(out)<B:
  m,t=heapq.heappop(pq)
  if -m!=gain[t]:
   if gain[t]:heapq.heappush(pq,(-gain[t],t))
   continue
  out.add(t)
  for w,n in cover[t]:
   if w in seen:continue
   seen.add(w)
   for k in byword[w]:gain[k]-=n
 return out

def marginal116(w,T,base):
 # Improvement guaranteed by allowing a single occurrence of one new token.
 if base[-1]<=1:return {}
 back=right116(w,T)
 assert base[-1]==back[0]
 ans={}
 for b in range(1,len(w)+1):
  goal=base[-1]-1-back[b]
  for a in range(b):
   if base[a]<goal:
    v=w[a:b];assert v not in T
    ans[v]=max(ans.get(v,0),goal-base[a])
 return ans

def greedyU116(h,B,P,S,owners):
 T=tokens116(set(),P,S)
 U=set(''.join(w for w,n in h))-T;T.update(U);assert len(U)<=B
 val=Counter();old={}
 def refresh(i):
  w,n=h[i]
  for t,a in old.get(i,{}).items():val[t]-=n*a
  old[i]=marginal116(w,T,path116(w,T)[0])
  for t,a in old[i].items():val[t]+=n*a
 for i in range(len(h)):refresh(i)
 while len(U)<B:
  m,t=min(((-a,t)for t,a in val.items()if a>0),default=(0,None))
  if not m:break
  assert t not in T
  U.add(t);T.add(t)
  for i in owners[t]:refresh(i)
 return U,P,S

def polish116(h,d,B,owners,limit):
 # Greedy exchanges. Exact cost differences on the union of all affected words.
 U,P,S=(set(i)for i in d)
 roles=(U,P,S)
 history=[]
 for step in range(limit):
  T=tokens116(*roles)
  # If removing one entry invalidates a token, all of its realizations use it.
  req={x:{(0,x)}for x in U}
  for p in P:
   for s in S:
    if not(p or s):continue
    key=p+s;z={(1,p),(2,s)}
    if key in req:req[key]&=z
    else:req[key]=z
  assert req.keys()==T
  bans=defaultdict(set)
  for token,uses in req.items():
   for r in uses:bans[r].add(token)
  affected=defaultdict(set);cost=[];gain=Counter();tokrole={}
  for i,(w,n)in enumerate(h):
   base,path=path116(w,T);a=base[-1]
   assert a<bad116;cost.append(a)
   for t in path:
    for r in req[t]:affected[r].add(i)
   possible={}
   for t,v in marginal116(w,T,base).items():
    if t not in tokrole:
     r=[(0,t)]
     for j in range(len(t)+1):
      if t[j:]in S:r.append((1,t[:j]))
      if t[:j]in P:r.append((2,t[j:]))
     tokrole[t]=r
    for k in tokrole[t]:possible[k]=max(possible.get(k,0),v)
   for r,g in possible.items():gain[r]+=g*n
  D=sum((a-1)*row[1]for row,a in zip(h,cost));history.append(D)
  assert len(history)<2 or history[-2]>D
  if not D:break
  best=None
  for role,items in enumerate(roles):
   drop=[]
   if len(items)<B:drop.append((0,None))
   for u in sorted(items):
    r=role,u
    if any(len(y)==1 for y in bans[r]):continue
    lost=0
    for i in affected[r]:
     a=path116(h[i][0],T,bans[r])[0][-1]
     assert cost[i]<=a<bad116
     lost+=h[i][1]*(a-cost[i])
    drop.append((lost,u))
   drop.sort(key=lambda p:(p[0],p[1]is not None,p[1]))
   add=sorted((-g,v)for (j,v),g in gain.items()if j==role and v not in items and g>0)
   for ng,v in add[:12]:
    use={v}if role==0 else ({v+s for s in S if v or s}if role==1 else {p+v for p in P if p or v})
    work=set()
    for y in use-T:work.update(owners.get(y,()))
    for lost,u in drop[:7]:
     r=(role,u);gain0=0
     for i in work|affected[r]:
      j=path116(h[i][0],T,bans[r],use)[0][-1]
      gain0+=(cost[i]-j)*h[i][1]
     if gain0>0 and (best is None or gain0>best[0]):best=(gain0,role,u,v)
  if best is None:break
  delta,role,u,v=best
  if u is not None:roles[role].remove(u)
  roles[role].add(v)
 return roles

def search116(h,B=156):
 owners=defaultdict(list)
 for i,(w,n)in enumerate(h):
  for s in sub116(w):owners[s].append(i)
 P,S=propose116(h,B)
 seeds={}
 def register(P,S):
  U=freqs116(h,B,P,S);T=tokens116(U,P,S)
  key=(tuple(sorted(P)),tuple(sorted(S)))
  seeds[key]=sum(n for w,n in h if w not in T)
  return U
 register(P,S)
 for side in (1,2):
  p,s=P,S
  for k in range(5):
   U=freqs116(h,B,p,s)
   if side==1:p=greedy116(h,B,U,1,s);s=greedy116(h,B,U,2,p)
   else:s=greedy116(h,B,U,2,p);p=greedy116(h,B,U,1,s)
   register(p,s)
 key=(tuple(sorted(P)),tuple(sorted(S)))
 best=None
 for a,b in sorted({key,*sorted(seeds,key=lambda z:(seeds[z],z))[:2]}):
  d=greedyU116(h,B,set(a),set(b),owners)
  d=polish116(h,d,B,owners,20)
  T=tokens116(*d)
  val=sum(n*(path116(w,T)[0][-1]-1)for w,n in h)
  if best is None or best[0]>val:best=val,d
 return best

def score116(hists,pre):
 out={}
 for v in tags:
  h=hists[v];val,d=search116(h)
  ans=verify116(h,d,156,pre[-1][v][2],lo116[v])
  assert ans[8]==val
  out[v]=ans
 return out

def toys116():
 def powerset(z):
  return [{v for v,flag in zip(z,b)if flag}for b in product(range(2),repeat=len(z))]
 pairs=pieces=0
 h=[('a',5),('ab',4),('abb',2),('bbb',3),('baaa',1)]
 for U,P,S in product(powerset(['a','ab','b']),powerset(['','b','a']),powerset(['','b','ab'])):
  T=tokens116(U,P,S);assert ''not in T
  for w,_ in h:
   best=bad116
   for flags in product((0,1),repeat=len(w)-1):
    j=0;ok=True
    for k,f in enumerate((*flags,1),1):
     if f:
      if w[j:k]not in T:ok=False;break
      j=k
    if ok:best=min(best,1+sum(flags))
    pieces+=1
   assert best==path116(w,T)[0][-1]==fresh116(w,U,P,S)
   pairs+=1
 # One impure group, one empty row, two separator losses within one group.
 rows,_=scan(b'<f1r.1,@P0>a.bb.aaa.?\\n<f1r.2,@P0>..\\n'.replace(b'\\n',b'\n'))
 assert [len(ws)for f,k,ws in rows]==[4,0] and rows[0][2][-1]is None
 test=verify116([('a',1),('aaa',1),('bb',1)],({'a','bb'},{'b',''},{'','b'}),2,3,1)
 assert test[7:10]==[1,2,[2,0,1]]
 assert verify116([('aa',1)],({'a'},set(),set()),1,9,1)[11][-1]
 assert not verify116([('aa',1)],({'a'},set(),set()),1,8,1)[11][-1]
 rng=random.Random(116)
 words=[''.join(seq)for m in range(1,6)for seq in product('ab',repeat=m)]
 h=sorted((w,rng.randrange(1,20))for w in words)
 T={'a','b'};base=path116('aaa',T)[0]
 assert marginal116('aaa',T,base)=={'aa':1,'aaa':2}
 for B in (2,3,4):
  D,d=search116(h,B)
  assert verify116(h,d,B,99,0)[8]==D
  assert all(len(v)<=B for v in d)
 return [pairs,pieces]

def verify_interval(data,pre):
 assert set(data)==set(tags)
 for k,r in data.items():
  L,u,p,s,ep,es,T,C,D,F,no,yes,sd,st=r
  n,R,m,g,types,*_=pre[1][k]
  assert L==lo116[k]<=C<=D and m==n-R
  assert 0<=min(u,p,s)<=max(u,p,s)<=156 and 0<T<=u+p*s-int(ep and es)
  assert all(v>=0 for v in F)and sum(F)==g and sum(F[1:])==C and sum(i*v for i,v in enumerate(F))==D
  assert no==[1000*L>q*(m+L)for q in rates116]
  assert yes==[1000*D<=q*(m+D)for q in rates116]and yes[-1]
  assert not any(x and y for x,y in zip(no,yes))and len(sd)==len(st)==64
def main():
 assert toys116()==[2560,9728]
 if sys.argv[1:]==['--toys']:
  print('Small dictionary, split, and path checks passed.');return
 p,a,b=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 for out in (a,b):verify_interval(out,p)
 assert all(a[k][10:12]==b[k][10:12]for k in tags)
 if sys.argv[1:]==['--aggregates']:
  print('Both sets of aggregate checks and synthetic tests passed, no original inputs used.');return
 assert len(sys.argv)==2,'argument: IVTFF_DIR (or --toys, --aggregates)'
 raw={v:(Path(sys.argv[1])/f).read_bytes()for v,f in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 h,pre=pre116(raw)
 assert p==pre and pre116(raw)==(h,pre)
 fresh=score116(h,p)
 verify_interval(fresh,p)
 print('Constructed and verified fresh dictionaries for all three. Counts can differ by LP solution.')
 for k in tags:print(k,'D:',fresh[k][8],'thresholds met:',fresh[k][11],'identical primary row:',fresh[k]==a[k])
if __name__=='__main__':main()

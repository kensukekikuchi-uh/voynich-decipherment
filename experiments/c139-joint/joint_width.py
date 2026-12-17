"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c137-pairs/joint_pairs.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="23387d7aa73022d421e0aa2a53fef6795988f6c2af92095469f23eff1c4c785b"
spec=importlib.util.spec_from_file_location("_verified139p137",src)
p137=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p137)
fp,digest,ser,tags=p137.fp,p137.digest,p137.ser,p137.tags
input99=p137.input99

from functools import lru_cache
from itertools import permutations,accumulate,product,combinations
from collections import defaultdict
from math import ceil,prod
from bisect import bisect_left,bisect_right
import random
def domains139(s,C,gaps,names):
 work=[]
 for g,i in names:
  a,b,h=gaps[g];v=h-i-1
  seq=defaultdict(list)
  for k in (range(a+i,b-v) if i else [a]):
   for z in (range(k+1,b-v+1) if v else [b]):
    seq[s[k:z]].append((k,z))
  work.append(seq)
 return work
def match139(A,B):
 return [tuple(sorted((a,b,c,d)for t in x.keys()&y.keys()for a,b in x[t]for c,d in y[t]))
  for x,y in zip(domains139(*A),domains139(*B))]
def prep139(raw,L):
 data,earlier=p137.prep137(raw,L)
 assert fp(earlier)=='937a6f94c1e43888427a87f87e6878804ca19991b0ba748ff8958fed90717066'
 out={};ledger={}
 for k,(A,B) in data.items():
  M=match139(A,B)
  assert len(M)==8
  r,b=earlier[k]
  ledger[k]=[r[3]+b[3],r[4]+b[4],max(ceil((z-x)/h)for t in (A,B)for x,z,h in t[2]),list(map(len,M)),fp(M)]
  out[k]=(A,B,M)
 return out,ledger

def add139(x,y):
 if x is None or y is None:return None
 return (x[0]+y[0],x[1]+y[1],max(x[2],y[2]))
ZERO139=(0,0,0)
def compatible139(x,y,n,W):
 return n<=y-x<=n*W
def path139(A,B,M,W,exist=False):
 # Linear chain of segment costs inside each gap. For a fixed surface interval
 # internal old cuts are deletions. Each new right cut is charged once.
 T=[A,B];n=len(M);I=range(n)
 if any(not h<=b-a<=h*W for s,C,gaps,ids in T for a,b,h in gaps):return None
 seq=[A[0],B[0]];sets=[set(A[1]),set(B[1])]
 base=ZERO139
 ctx={};edges=[];owners=defaultdict(list)
 for d,(s,C,gaps,ids)in enumerate(T):
  for i,(g,j)in enumerate(ids):owners[d,g].append((j,i))
  for g,(a,b,h)in enumerate(gaps):
   q=sorted(owners[d,g])
   for i,(j,v)in enumerate(q):
    ctx[v,d]=(a,b,h,j,g,i==0,i==len(q)-1)
    if i:
     t,u=q[i-1]
     edges.append((u,v,d,j-t-1,b))
   if g:
    x=gaps[g-1][1];y=a
    assert 0<=x<y
    old=bisect_left(C,y)-bisect_right(C,x)
    base=add139(base,(int(x not in sets[d])+int(y not in sets[d])+old,-int(x in sets[d]and y in sets[d]and not old),0))
 @lru_cache(None)
 def term(d,x,y,b):
  assert 1<=y-x<=W
  C=T[d][1]
  old=bisect_left(C,y)-bisect_right(C,x)
  return (old+int(y!=b and y not in sets[d]),-int(not old and x in sets[d]and y in sets[d]),y-x)
 # F returns (lexicographic cost, witness cuts without the start).
 @lru_cache(None)
 def F(d,x,y,k,b):
  if not compatible139(x,y,k,W):return None,None
  if not k:return ZERO139,()
  if exist:return ZERO139,()
  best=None;trace=None
  for r in range(max(x+1,y-W*(k-1)),min(x+W,y-(k-1))+1):
   nxt,wit=F(d,r,y,k-1,b)
   new=add139(term(d,x,r,b),nxt)
   if best is None or new<best:best,trace=new,(r,)+wit
  assert best is not None
  return best,trace
 for d,(s,C,gaps,ids)in enumerate(T):
  for g,(x,y,h)in enumerate(gaps):
   if not owners[d,g]:base=add139(base,F(d,x,y,h,y)[0])
 assert base is not None
 admissible=[]
 for i in I:
  rows=[]
  for w in M[i]:
   m=w[1]-w[0]
   if not 1<=m<=W:continue
   unary=ZERO139
   for d in (0,1):
    x,y=w[d*2:d*2+2]
    a,b,h,j,g,left,right=ctx[i,d]
    if not(compatible139(a,x,j,W)and compatible139(y,b,h-1-j,W)):break
    if not exist:
     unary=add139(unary,term(d,x,y,b))
     if left:unary=add139(unary,F(d,a,x,j,b)[0])
     if right:unary=add139(unary,F(d,y,b,h-1-j,b)[0])
   else:rows.append((w,unary))
  if not rows:return None
  admissible.append(rows)
 # Exact arc filtering, including parallel constraints on both strings.
 while True:
  before=sum(map(len,admissible))
  for u,v,d,m,b in edges:
   for i,j,xi,xj,sign in [(u,v,2*d+1,2*d,1),(v,u,2*d,2*d+1,-1)]:
    ok={z[xj]for z,_ in admissible[j]}
    good={x for x in {w[xi]for w,_ in admissible[i]} if any(m<=sign*(y-x)<=W*m for y in ok)}
    admissible[i]=[(w,c) for w,c in admissible[i]if w[xi]in good]
    if not admissible[i]:return None
  if before==sum(map(len,admissible)):break
 # Choose an order minimizing a bound on frontier transition counts.
 cutsets={};limits={}
 for mask in range(1<<n):
  frontier=[];limit=1
  for ei,(u,v,d,j,b)in enumerate(edges):
   if mask>>u&1==mask>>v&1:continue
   frontier.append(ei)
   owner,axis=(u,2*d+1)if mask>>u&1 else(v,2*d)
   limit*=len({w[axis]for w,c in admissible[owner]})
  cutsets[mask]=tuple(frontier);limits[mask]=limit
 @lru_cache(None)
 def optimal(mask):
  if mask==(1<<n)-1:return 0,()
  cand=[]
  for i in I:
   if mask>>i&1:continue
   z,q=optimal(mask|(1<<i))
   cand.append((z+limits[mask]*len(admissible[i]),(i,)+q))
  return min(cand)
 order=optimal(0)[1];masks=tuple(accumulate((1<<i for i in order),initial=0))
 @lru_cache(None)
 def rec(t,state):
  if t==n:return ZERO139,()
  i=order[t];prev=masks[t];nxt=masks[t+1]
  saved=dict(zip(cutsets[prev],state));opt=None;trace=None
  for w,addon in admissible[i]:
   if opt and addon[0]>opt[0]:continue
   value=addon
   for ei,x in saved.items():
    u,v,d,j,b=edges[ei]
    if i==v:step=F(d,x,w[2*d],j,b)[0]
    elif i==u:step=F(d,w[2*d+1],x,j,b)[0]
    else:continue
    if step is None:break
    value=add139(value,step)
   else:
    if opt and value[0]>opt[0]:continue
    nextstate=[]
    for ei in cutsets[nxt]:
     u,v,d,j,b=edges[ei]
     if ei in saved:nextstate.append(saved[ei])
     else:nextstate.append(w[2*d+int(i==u)])
    later,path=rec(t+1,tuple(nextstate))
    if later is None:continue
    merit=add139(value,later)
    if opt is None or merit<opt:
     opt,trace=merit,(w,)+path
     if exist:break
  return opt,trace
 best,path=rec(0,())
 rec.cache_clear()
 if best is None:
  F.cache_clear();term.cache_clear();return None
 if exist:return True
 objective=add139(best,base)
 assigned=dict(zip(order,path));check=ZERO139;reading=[[]for _ in I]
 for d,(s,C,gaps,ids)in enumerate(T):
  whole=[0];longest=0
  for g,(a,b,h)in enumerate(gaps):
   if g:whole.append(a)
   x=a;k=0
   for j,i in sorted(owners[d,g]):
    y,z=assigned[i][2*d:2*d+2]
    whole.extend(F(d,x,y,j-k,b)[1]);whole.append(z)
    assert s[y:z]
    reading[i].append(s[y:z]);x=z;k=j+1
   whole.extend(F(d,x,b,h-k,b)[1])
   unit=whole[-h-1:]
   assert len(unit)==h+1 and (unit[0],unit[-1])==(a,b)
   assert all(0<y-x<=W for x,y in zip(unit,unit[1:]))
   longest=max(longest,max(y-x for x,y in zip(unit,unit[1:])))
  assert whole[0]==0 and whole[-1]==len(s) and len(whole)==sum(h for a,b,h in gaps)+len(gaps)
  assert all(x<y for x,y in zip(whole,whole[1:]))
  check=add139(check,(len(set(C)^set(whole)),-len(set(zip(C,C[1:]))&set(zip(whole,whole[1:]))),longest))
 assert all(x==y for x,y in reading)
 assert check==objective
 F.cache_clear();term.cache_clear()
 return [objective[0],-objective[1],objective[2]]
def score139(data):
 out={}
 for key,(A,B,M) in data.items():
  @lru_cache(None)
  def run(w):return path139(A,B,M,w)
  hi=361
  general=run(hi)
  if general is None:
   out[key]=[-1]*8;continue
  hi=general[2];lo=0
  while lo+1<hi:
   mid=(lo+hi)//2
   if path139(A,B,M,mid,True):hi=mid
   else:lo=mid
  tight=run(hi)
  assert tight is not None and tight[2]==hi
  if hi>1:assert path139(A,B,M,hi-1,True)is None
  assert hi<=general[2]
  t=run(12)if hi<=12 else None
  assert t is not None or hi>12
  out[key]=general+[hi]+tight[:2]+(t[:2]if t else [-1,-1])
 return out

def brute139(S,W):
 seq,C,gaps,names=S
 out=defaultdict(list)
 table=[[(a,)+v+(b,) for v in combinations(range(a+1,b),h-1)]for a,b,h in gaps]
 for rows in product(*table):
  lengths=[b-a for row in rows for a,b in zip(row,row[1:])]
  if max(lengths)>W:continue
  key=tuple(seq[rows[g][j]:rows[g][j+1]]for g,j in names)
  cuts=tuple(x for row in rows for x in row)
  out[key].append((len(set(C)^set(cuts)),-len(set(zip(C,C[1:]))&set(zip(cuts,cuts[1:]))),max(lengths)))
 return out
def toys139():
 rnd=random.Random(171239)
 checks=0;hits=0
 for rep in range(240):
  def generate():
   n=rnd.randrange(5,11)
   seq=''.join(rnd.choice('x' if rep%4==0 else 'xxy#')for _ in range(n))
   C=tuple([0]+[k for k in range(1,n)if rnd.randrange(2)]+[n])
   ct=rnd.randrange(min(3,(n-1)//2)+1)
   a=[0]+sorted(rnd.sample(range(1,n),2*ct))+[n]
   intervals=list(zip(a[::2],a[1::2]))
   gaps=[(x,y,rnd.randint(1,y-x))for x,y in intervals]
   places=[(g,j) for g,(x,y,h)in enumerate(gaps)for j in range(h)]
   return seq,C,gaps,places
  a,b=generate(),generate()
  n=rnd.randint(1,min(len(a[-1]),len(b[-1]),5))
  A=a[:3]+(rnd.sample(a[-1],n),);B=b[:3]+(rnd.sample(b[-1],n),)
  M=match139(A,B)
  for W in (1,2,3,9,10):
   x,y=brute139(A,W),brute139(B,W)
   best=min((add139(min(x[k]),min(y[k]))for k in x.keys()&y.keys()),default=None)
   ans=[best[0],-best[1],best[2]]if best else None
   assert path139(A,B,M,W)==ans
   assert bool(path139(A,B,M,W,True))==bool(ans)
   hits+=int(ans is not None);checks+=1
 return [checks,hits]

def audit139(p,s):
 assert fp(p)=='8001d05fe49bb63fe6552aef086fc28dc7a8cbb66052d505ee2735d39513b4ab'
 assert fp(s)=='7cfc5998e0a6fbf5d38d86fb393071d9cc601a129843c705f5674dfd1545d471'
 assert set(p)==set(s)=={v+x for v in tags for x in 'CD'}
 for key,row in s.items():
  e,u,w,a,h=p[key]
  assert w>=1 and len(a)==8 and len(h)==64
  if row[0]<0:
   assert row==[-1]*8;continue
  E,U,W,m,EM,UM,EL,UL=row
  assert min(a)>0 and w<=m<=W<=361
  assert e<=E<=EM and 0<=U<=u and 0<=UM<=u and 0==(E-e)%2==(EM-e)%2
  if m>12:assert EL==UL==-1
  else:
   assert (E,-U)<=(EL,-UL)<=(EM,-UM)
   assert (EL-e)%2==0
def main():
 assert toys139()==[1200,234]
 if sys.argv[1:]==['--toys']:
  print('1200 synthetic cases checked, including 234 feasible.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit139(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('All six signatures and range checks passed.');return
 assert len(sys.argv)==4,'use IVTFF_DIR ROOSTER_HAN_FILE BEE_HAN_FILE'
 raw={v:(Path(sys.argv[1])/name).read_bytes() for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 L=p137.labels137(*(Path(f).read_text(encoding='utf-8').rstrip('\r\n')for f in sys.argv[2:]))
 ready,pr=prep139(raw,L)
 assert pr==p and prep139(raw,L)==(ready,p)
 assert score139(ready)==s
 print('All pair domains, co-feasibility and optima reproduced.')
if __name__=='__main__':main()

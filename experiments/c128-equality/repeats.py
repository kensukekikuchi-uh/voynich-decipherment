"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c126-selection/choices.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="c6584853c101e82bd9fbeb5cb995375cf7d12ebd7aac53a4ef5f2427b5ad8e29"
spec=importlib.util.spec_from_file_location("_verified128prior",src)
prior=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)

from itertools import combinations, product
from collections import Counter
from functools import lru_cache
import random,re
WEIGHTS=(6,8,12,361)

def prepare128(h,r):
 (n,marks,g),old=prior.parse(h,r)
 assert prior.fp(old)=='98652e1c00c25f1ddd1d571ecb762e68ffd68ea917b48c82cc9ca253da6412d8'
 text=r.removeprefix('<f105v.32>').strip().replace('[','').replace(']','')
 ids={}
 U=[tuple(ids.setdefault(c,len(ids)) for c in v)for v in h.split('主')]
 U=tuple(U)
 assert list(map(len,U))==g
 count=Counter(Counter(c for x in U for c in x).values())
 assert count=={1:48,2:8}
 assert len(text)==361
 rows=[];errs=[];work=[]
 for w in combinations(marks,8):
  out=tuple(text[i:j] for i,j in zip([0]+[b for a,b,c in w],[a for a,b,c in w]+[n]))
  dist=[len(v)-5*len(u) for u,v in zip(U,out)]
  assert sum(map(len,out))+sum(b-a for a,b,c in w)==n
  equiv=int(sum(c for a,b,c in w)==4)
  ok=[int(all(len(u)<=len(v)<=t*len(u) for u,v in zip(U,out)))for t in WEIGHTS]
  rows.append([equiv,sum(x*x for x in dist),sum(abs(x)>=5 for x in dist),ok])
  errs.append(dist);work.append(out)
 assert prior.fp(errs)=='cc8e1411e6e3aa6ba6be48c0d0980a5cf0d8e9049285aa8cbd676e101cb666fb'
 assert len(rows)==6435
 return (U,rows,work),[prior.fp(old),prior.fp(errs),prior.fp(U),[48,8],prior.fp(rows),[sum(t) for t in zip(*(r[-1]for r in rows))]]

def names128(U):
 by={}
 for i,g in enumerate(U):
  for j,c in enumerate(g):by.setdefault(c,[]).append((i,j))
 assert all(len(v)<=2 for v in by.values())
 return tuple(tuple(v)for v in by.values() if len(v)==2)
def fill128(n,e,w):
 # Return a legal partition into n unconstrained symbols.
 assert n<=e<=n*w
 for i in range(n):
  d=min(w,e-(n-i-1));yield d;e-=d
 assert not e

def solve128(U,V,W):
 if any(not len(u)<=len(v)<=len(u)*W for u,v in zip(U,V)):return -1
 pairs=names128(U)
 # A free span: (number of free source characters to the left,
 # number to the right, target interval endpoints).
 knots=[{}for u in U]
 def slot(a,j):
  q=knots[a];lo,hi=0,len(V[a]);s,t=j,len(U[a])-1-j
  for u,(b,e) in q.items():
   if u<j and e>lo:lo,s=e,j-u-1
   if u>j and b<hi:hi,t=b,u-j-1
  return s,t,lo,hi
 def starts(sp,len0):
  s,t,lo,hi=sp
  return max(lo+s,hi-t*W-len0),min(lo+s*W,hi-t-len0)
 def domain(k,X,Y):
  ((a,i),(b,j))=pairs[k]
  s,t,lo,hi=X;v,u,l,r=Y
  same=a==b and lo==l
  left=max(1,hi-lo-(s+t)*W,r-l-(v+u)*W)
  right=min(W,hi-lo-s-t,r-l-v-u)
  for d in range(left,right+1):
   ii,jj=starts(X,d);kk,ll=starts(Y,d)
   if ii>jj or kk>ll:continue
   for m in range(ii,jj+1):
    a1=kk;b1=ll
    if same:
     mid=j-i-1
     a1=max(a1,m+d+mid);b1=min(b1,m+d+mid*W)
    if a1>b1:continue
    word=V[a][m:m+d]
    z=V[b].find(word,a1,b1+d)
    while z!=-1:
     yield (m,m+d,z,z+d)
     z=V[b].find(word,z+1,b1+d)
 def check(take):
  pieces=[]
  for i,(u,v)in enumerate(zip(U,V)):
   ledger=knots[i];spans=[];s=0;off=0
   for j,(a,b) in sorted(ledger.items())+[(len(u),(len(v),len(v)))]:
    for d in fill128(j-s,a-off,W):
     spans.append(v[off:off+d]);off+=d
    if j<len(u):spans.append(v[a:b]);s=j+1;off=b
   assert len(spans)==len(u)and ''.join(spans)==v and all(1<=len(p)<=W for p in spans)
   pieces.append(spans)
  ok=[pieces[a][i]==pieces[b][j]for (a,i),(b,j)in pairs]
  assert all(ok[k]for k in take)
  return sum(ok)
 best=check(())
 def search(free,take):
  nonlocal best
  if len(take)+len(free)<=best:return
  ok={}
  for k in free:
   a,b=pairs[k]
   X,Y=slot(*a),slot(*b)
   trial=domain(k,X,Y);first=next(trial,None)
   if first is None:continue
   q1=X[3]-X[2]-X[0]-X[1];q2=Y[3]-Y[2]-Y[0]-Y[1]
   weight=(q1 if X[0] and X[1]else 1)*(q2 if Y[0] and Y[1]else 1)*min(W,q1,q2)
   ok[k]=(weight,first,trial)
  upper=len(take)+len(ok)
  if upper<=best:return
  if not ok:
   best=max(best,check(take));return
  k=min(ok,key=lambda k:(ok[k][0],k));_,head,cands=ok.pop(k)
  (a,i),(b,j)=pairs[k]
  rest=tuple(ok);nxt=take+(k,)
  while head is not None:
   knots[a][i]=head[0],head[1];knots[b][j]=head[2],head[3]
   search(rest,nxt)
   del knots[a][i];del knots[b][j]
   if best>=upper:return
   head=next(cands,None)
  search(rest,take)
 search(tuple(range(len(pairs))),())
 assert 0<=best<=len(pairs)
 return best

def assemble128(rows,values):
 groups={}
 for key,mode in product('AB','OTS'):
  pick=[(i,s)for i,(b,s,n,L)in enumerate(rows) if (key=='A'or b) and (mode=='O'or mode=='T'and n<=2 or mode=='S'and s==106)]
  out=[]
  for j in range(len(WEIGHTS)):
   dist=Counter(values[i][j]for i,_ in pick)
   mx=max(dist,default=-1)
   out.append([len(pick),[dist[d]for d in range(-1,9)],mx,dist[mx] if mx>=0 else 0,min((s for i,s in pick if mx>=0 and values[i][j]==mx),default=-1)])
  groups[key+mode]=out
 return [prior.fp(values),groups]
def score128(U,rows,work):
 values=[]
 for sig,V in zip(rows,work,strict=True):
  ans=[]
  for W,ok in zip(WEIGHTS,sig[3]):
   if not ok:ans.append(-1);continue
   if ans and ans[-1]==8:ans.append(8);continue
   m=solve128(U,V,W)
   assert m>=0
   ans.append(m)
  assert ans==sorted(ans)
  values.append(ans)
 return assemble128(rows,values)
def toys128():
 rng=random.Random(94128)
 def split(n,y,c):
  if n==0:
   if not y:yield []
   return
  for d in range(1,min(c,len(y))+1):
   for other in split(n-1,y[d:],c):yield [y[:d]]+other
 cases=cnt=0
 for U in [((0,0),),((0,1,0,1),),((0,1,2),(0,2,1)),((0,1,2,0),(1,2)),((0,),(),(0,)),((0,1,2,3),),((0,1),(2,1,0,2))]:
  for W in [1,2,3,7,361]:
   for _ in range(24):
    V=tuple(''.join(rng.choice('aba')for _ in range(rng.randrange(max(1,3*len(u)+1))))for u in U)
    target=-1
    for words in product(*(split(len(u),v,W)for u,v in zip(U,V))):
     kv={};z=0
     for u,w in zip(U,words):
      for k,b in zip(u,w,strict=True):
       if k in kv:z+=int(kv[k]==b)
       kv[k]=b
     cnt+=1;target=max(target,z)
    assert solve128(U,V,W)==target
    cases+=1
 assert solve128(((0,1),(0,1)),('ax','ay'),10)==1
 assert solve128(((0,0),),('aaaa',),2)==1 and solve128(((0,0),),('aaab',),3)==0
 return [cases,cnt]

def audit128(p,s):
 assert prior.fp(p)=='77836b095a4350872340b29a5dfbd0c3e5c9c819939c402b0dde94e959039800'
 assert prior.fp(s)=='3a16fc8f5ceba5aee45edd7cfae3d26bb8e93e91c2373f68707c5b99aeb0b2bb'
 assert p[3]==[48,8] and p[5]==[2,10,150,2686] and len(s[0])==64
 for name,table in s[1].items():
  assert len(table)==4 and all(row[0]==table[0][0] for row in table)
  for j,(n,hist,top,ties,best) in enumerate(table):
   assert sum(hist)==n and len(hist)==10 and min(hist)>=0
   assert top==max(i-1 for i,q in enumerate(hist)if q)
   assert ties==(hist[top+1]if top>=0 else 0)
   assert (best>=106)==(top>=0)
   if name=='AO':assert n-hist[0]==p[5][j]
   if j:assert table[j-1][2]<=top
   if name.startswith('B'):
    assert all(a<=b for a,b in zip(hist,s[1]['A'+name[1]][j][1]))
 assert [r[2]for r in s[1]['AO']]==[1,5,7,8]
 assert [r[2]for r in s[1]['AS']]==[-1,5,5,6]
 assert s[1]['AO'][-1][2:]==[8,228,361] and s[1]['BO'][-1][2:]==[8,50,361]
def main():
 assert toys128()==[840,15287]
 if sys.argv[1:]==['--toys']:
  print('Small explicit partitions and repeat checks passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit128(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('All support totals and maxima checked.');return
 assert len(sys.argv)==2,'supply the two complete lines as in C126'
 h,row=(x.strip()for x in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines()if x.strip())
 args,pre=prepare128(h,row)
 assert pre==p and prepare128(h,row)==(args,p)
 assert score128(*args)==s
 print('Complete spelling-consistency bounds match.')
if __name__=='__main__':main()

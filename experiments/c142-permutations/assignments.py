"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c139-joint/joint_width.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="29b2327347e7446246f3d7eb3e9049d929be1219c4d483510167dfbf33b710f6"
spec=importlib.util.spec_from_file_location("_verified142p139",src)
p139=importlib.util.module_from_spec(spec)
spec.loader.exec_module(p139)
fp,digest,ser,tags=p139.fp,p139.digest,p139.ser,p139.tags
input99=p139.input99
import random
from collections import Counter
from functools import lru_cache
from itertools import permutations,product,combinations
from bisect import bisect_left,bisect_right
from operator import and_
from functools import reduce
def prep142(raw,L):
 D,E=p139.prep139(raw,L)
 assert fp(E)=='8001d05fe49bb63fe6552aef086fc28dc7a8cbb66052d505ee2735d39513b4ab'
 for v in tags:
  x,y,C=D[v+'C'];a,b,K=D[v+'D']
  assert C==K and all((p[0],p[2:])==(q[0],q[2:])for p,q in [(x,a),(y,b)])
 return D,E
def sets142(A,B,H):
 # Binary CSP over the two collections of slots. Only the selected links
 # participate. Each link occupies an interval in each string.
 n=len(A[3]);X=range(n);L=range(n*n)
 assert n==len(B[3])
 if any(not h<=b-a<=H*h for R in [A,B] for a,b,h in R[2]):return lambda _:False,lambda:None
 def spans(R):
  out=[]
  for g,j in R[3]:
   a,b,h=R[2][g];k=h-1-j
   ans={}
   for lo in range(a+j,min(a+j*H,b-1-k)+1):
    for hi in range(max(lo+1,b-k*H),min(lo+H,b-k)+1):
     ans.setdefault(R[0][lo:hi],[]).append((lo,hi))
   out.append(ans)
  return out
 P=spans(A);Q=spans(B)
 dom=[];full=[];idx=[];site=[]
 for i,j in product(X,X):
  pairs=[x+y for t in sorted(P[i].keys() & Q[j].keys())for x in P[i][t]for y in Q[j][t]]
  dom.append(pairs)
  full.append((1<<len(pairs))-1);index=[]
  for axis in range(4):
   # Prefix-bit masks, boundaries inclusive in the required interval.
   by={}
   for m,r in enumerate(pairs):by[r[axis]]=by.get(r[axis],0)|(1<<m)
   seq=sorted(by);masks=[0]
   for value in seq:masks.append(masks[-1]|by[value])
   index.append((seq,masks))
  idx.append(index)
  site.append([A[3][i],B[3][j]])
 edges=[]
 for s in L:
  neighbors={}
  for t in L:
   if s//n==t//n or s%n==t%n:continue
   terms=[]
   for d,((g,j),(G,k)) in enumerate(zip(site[s],site[t])):
    if g!=G:continue
    v=abs(j-k)-1
    assert v>=0
    if j<k:terms.append((2*d+1,2*d,v,H*v))
    else:terms.append((2*d,2*d+1,-H*v,-v))
   if terms:neighbors[t]=terms
  edges.append(neighbors)
 @lru_cache(90000)
 def compat(s,u,t):
  row=dom[s][u]
  mask=full[t]
  for x,y,lo,hi in edges[s][t]:
   seq,prefix=idx[t][y];a=row[x]
   mask&=prefix[bisect_right(seq,a+hi)]^prefix[bisect_left(seq,a+lo)]
  return mask
 @lru_cache(60000)
 def rec(todo):
  if not todo:return True
  if len(todo)==1:return bool(todo[0][1])
  s,available=min(todo,key=lambda q:q[1].bit_count())
  if not available:return False
  others=tuple(q for q in todo if q[0]!=s)
  if not any(t in edges[s]for t,_ in others):return rec(others)
  seen=set()
  while available:
   bit=available&-available;available^=bit;u=bit.bit_length()-1
   new=[]
   for t,m in others:
    if t in edges[s]:m&=compat(s,u,t)
    if not m:break
    new.append((t,m))
   else:
    future=tuple(new)
    if future in seen:continue
    if rec(future):return True
    seen.add(future)
  return False
 def check(S):
  if not all(full[t] for t in S):return False
  return rec(tuple((t,full[t])for t in S))
 def close():
  rec.cache_clear();compat.cache_clear()
 return check,close
def table142(A,B,H=(8,12,39,40,361)):
 n=len(A[3]);X=range(n);allm=(1<<n)-1
 links=[tuple(i*n+j for i,j in enumerate(p))for p in permutations(X)]
 out=[[0]*7 for _ in links]
 for t,h in enumerate(H):
  check,close=sets142(A,B,h)
  for row,S in zip(out,links):
   row[t]=int(t>0 and row[t-1] or check(S))
   if t<2:
    J=allm if row[t] else (row[5] if t else 0)
    if not row[t]:
     for i in X:
      if not J>>i&1 and check(S[:i]+S[i+1:]):J|=1<<i
    row[5+t]=J
  close()
 for z in out:
  assert z[:5]==sorted(z[:5])
  assert z[5]&z[6]==z[5] and all(not z[i]or z[5+i]==allm for i in range(2))
 return out
def summary142(rows):
 assert len(rows)==40320
 out=[fp(rows),rows[0],[sum(z[t]for z in rows)for t in range(5)]]
 for t in (0,1):
  value=[(z[t],z[5+t].bit_count()) for z in rows]
  obs=value[0];k=obs[1]
  counts=Counter(v for f,v in value)
  out.append([[counts[j]for j in range(9)],k,sum(n for j,n in counts.items() if j>k),counts[k],sum(a>obs for a in value),value.count(obs)])
 return out
def score142(D):
 out={};joint=None
 for v in tags:
  rows=table142(*D[v+'C'][:2]);out[v]=summary142(rows)
  if joint is None:joint=rows
  else:joint=[[x&y for x,y in zip(a,b)] for a,b in zip(joint,rows)]
 out['ALL']=summary142(joint)
 return out
def toys142():
 rng=random.Random(551234);cnt=0
 def draw(n):
  q=rng.randint(n,n+2)
  k=rng.randint(1,min(q,3))
  sp=sorted(rng.sample(range(1,q),k-1))
  h=[r-l for l,r in zip([0]+sp,sp+[q])]
  L='';G=[];units=[]
  for i,r in enumerate(h):
   if i:L+='@'
   t=len(L)
   L+=''.join(rng.choice('fgh') for _ in range(r+rng.randint(0,2)))
   G.append((t,len(L),r));units.extend((i,j)for j in range(r))
  return L,(),G,rng.sample(units,n)
 def brute(q,W):
  opts=[]
  for a,b,h in q[2]:
   z=[]
   for cut in combinations(range(a+1,b),h-1):
    r=(a,)+cut+(b,)
    if all(y-x<=W for x,y in zip(r,r[1:])):
     z.append([q[0][x:y]for x,y in zip(r,r[1:])])
   opts.append(z)
  return set(tuple(segments[i][j]for i,j in q[3])for segments in product(*opts))
 for n in range(1,5):
  for _ in range(14):
   A=draw(n);B=draw(n)
   if _%5==0:B=A
   if _%5==1:A=('a'*len(A[0]),)+A[1:];B=('a'*len(B[0]),)+B[1:]
   H=[1,2,3,4,10];got=table142(A,B,H)
   for t,W in enumerate(H):
    aa=brute(A,W);bb=brute(B,W)
    for r,p in zip(got,permutations(range(n))):
     def drop(i):
      return any(all(j==i or a[j]==b[z]for j,z in enumerate(p))for a in aa for b in bb)
     assert r[t]==drop(-1);cnt+=1
     if t<2:
      assert sum(drop(i)<<i for i in range(n))==r[5+t];cnt+=n
 return cnt
def public142(full):
 assert fp(full)=='d321fb075a92468090b2bfe80474ae5be8879be91dfe3e93ce6ef06d47692ba0'
 for r in full.values():
  r[1][5:]=[v.bit_count() for v in r[1][5:]]
 return full
def audit142(p,s):
 assert p==['8001d05fe49bb63fe6552aef086fc28dc7a8cbb66052d505ee2735d39513b4ab','7cfc5998e0a6fbf5d38d86fb393071d9cc601a129843c705f5674dfd1545d471']
 assert fp(s)=='8373fea8f1f147e22c77ccf3dfa0be8ee989f434f3ddf251f83eb11a467fce27'
 assert set(s)==set(tags)|{'ALL'}
 for key,(h,r,F,a,b)in s.items():
  assert len(h)==64 and r[:5]==[0,0,0,1,1] and F==sorted(F)
  for i,(dist,k,high,equal,better,tie)in enumerate([a,b]):
   assert sum(dist)==40320 and k==r[i+5]==i+1
   assert dist[-1]>=F[i]and high==sum(dist[k+1:])and dist[k]==equal
   assert k<8 and better==high and tie==equal
 assert all(s['ALL'][2][t]<=min(s[v][2][t]for v in tags)for t in range(5))
 assert all(s['ALL'][1]==s[t][1]for t in tags)
 return [key for key in sorted(s)if 20*sum(s[key][4][-2:])<=40320]
def main():
 assert toys142()==5642
 if sys.argv[1:]==['--toys']:
  print('5642 direct checks passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 passed=audit142(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('Four aggregate ledgers checked; gate: %d/4.'%len(passed));return
 assert len(sys.argv)==4,'use IVTFF_DIR ROOSTER_HAN_FILE BEE_HAN_FILE'
 raw={v:(Path(sys.argv[1])/name).read_bytes() for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 L=p139.p137.labels137(*(Path(f).read_text(encoding='utf-8').rstrip('\r\n')for f in sys.argv[2:]))
 d,a=prep142(raw,L)
 r=p139.score139(d)
 p139.audit139(a,r)
 assert [fp(a),fp(r)]==p and (d,a)==prep142(raw,L)
 assert public142(score142(d))==s
 print('All 40320 assignments in each transcription reproduced.')
if __name__=='__main__':main()

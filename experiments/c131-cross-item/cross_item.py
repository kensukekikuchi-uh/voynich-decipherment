"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c128-equality/repeats.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="f4ad9936f69e174fad9a64bffd4d69ebc6dfdadd117b6f942df51652098ad8a5"
spec=importlib.util.spec_from_file_location("_verified131base",src)
base=importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
prior,prepare128,names128=base.prior,base.prepare128,base.names128

from collections import Counter
from itertools import product,combinations
import random,re
WEIGHTS131=list(product((1,2,3,4),(12,361)))
def prepare131(h,row,H,t):
 (_,rows,work),p=prepare128(h,row)
 assert prior.fp(p)=='77836b095a4350872340b29a5dfbd0c3e5c9c819939c402b0dde94e959039800'
 assert prior.sha(H)=='184790d2bd967be375c125c3044616343857b3acba4a2d486fe3398d8bc447bd'
 assert prior.sha(t)=='99d0d1ea1656571bbba25c31f21015330d9cb3a65d1779866f45879859a4b1aa'
 cap=[2,12,12,8,3,2];seq=[13,64,63,40,17,15]
 bs=['daiin','chdy','daiin','chedy','daiin','']
 B=re.split('[主令气]',H)
 assert list(map(len,B))==cap and ''.join(re.findall('[主令气]',H))=='主令主气主'
 V=[];a=0
 for n,w in zip(seq,bs):
  V.append(t[a:a+n]);a+=n
  assert t[a:a+len(w)]==w
  a+=len(w)
 assert a==len(t)
 allowed={c for c in H if c not in '主令气'and h.count(c)==H.count(c)==1}
 assert len(allowed)==8
 ids={};L=[]
 for s in h.split('主')+B:
  u=[]
  for c in s:
   key=c if c in allowed else len(ids)
   u.append(ids.setdefault(key,len(ids)))
  L.append(tuple(u))
 U=tuple(L)
 counts=Counter(Counter(c for u in U for c in u).values())
 assert counts=={1:87,2:8}
 mat=[];allv=[]
 for z in work:
  v=z+tuple(V)
  mat.append([int(all(d*len(u)<=len(gg)<=w*len(u)for u,gg in zip(U,v)))for d,w in WEIGHTS131])
  allv.append(v)
 return (U,allv,mat,rows),[prior.fp(p),prior.sha(H),prior.sha(t),prior.fp(U),[87,8],prior.fp(mat),list(map(sum,zip(*mat)))]

def fill131(n,e,d0,w):
 assert d0*n<=e<=n*w
 for i in range(n):
  d=min(w,e-(n-i-1)*d0)
  yield d
  e-=d
 assert not e
def solve131(U,V,d0,W):
 if any(not d0*len(u)<=len(v)<=len(u)*W for u,v in zip(U,V)):return -1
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
  return max(lo+s*d0,hi-t*W-len0),min(lo+s*W,hi-t*d0-len0)
 def domain(k,X,Y):
  ((a,i),(b,j))=pairs[k]
  s,t,lo,hi=X;v,u,l,r=Y
  same=a==b and lo==l
  left=max(d0,hi-lo-(s+t)*W,r-l-(v+u)*W)
  right=min(W,hi-lo-(s+t)*d0,r-l-(v+u)*d0)
  for d in range(left,right+1):
   ii,jj=starts(X,d);kk,ll=starts(Y,d)
   if ii>jj or kk>ll:continue
   for m in range(ii,jj+1):
    a1=kk;b1=ll
    if same:
     mid=j-i-1
     a1=max(a1,m+d+mid*d0);b1=min(b1,m+d+mid*W)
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
    for d in fill131(j-s,a-off,d0,W):
     spans.append(v[off:off+d]);off+=d
    if j<len(u):spans.append(v[a:b]);s=j+1;off=b
   assert len(spans)==len(u)and ''.join(spans)==v and all(d0<=len(p)<=W for p in spans)
   pieces.append(spans)
  ok=[pieces[a][i]==pieces[b][j]for (a,i),(b,j)in pairs]
  assert all(ok[k]for k in take)
  return sum(ok)
 def search(free):
  if not free:
   assert check(range(len(pairs)))==len(pairs)
   return 1
  ok={}
  for k in free:
   a,b=pairs[k]
   X,Y=slot(*a),slot(*b)
   trial=domain(k,X,Y);first=next(trial,None)
   if first is None:return 0
   q1=X[3]-X[2]-d0*(X[0]+X[1]);q2=Y[3]-Y[2]-d0*(Y[0]+Y[1])
   weight=(q1 if X[0] and X[1]else 1)*(q2 if Y[0] and Y[1]else 1)*min(W,q1,q2)
   ok[k]=(weight,first,trial)
  k=min(ok,key=lambda k:(ok[k][0],k));_,head,cands=ok.pop(k)
  (a,i),(b,j)=pairs[k]
  rest=tuple(ok)
  while head is not None:
   knots[a][i]=head[0],head[1];knots[b][j]=head[2],head[3]
   if search(rest):return 1
   del knots[a][i];del knots[b][j]
   head=next(cands,None)
  return 0
 return search(tuple(range(len(pairs))))

def score131(U,allv,mat,rows):
 values=[]
 for v,ok in zip(allv,mat):
  res=[solve131(U,v,d,w)if x else -1 for (d,w),x in zip(WEIGHTS131,ok)]
  assert all(int(a>=0)==b for a,b in zip(res,ok))
  assert all(a>=b for a,b in zip(res,res[2:]))
  assert all(a<=b for a,b in zip(res[0::2],res[1::2]))
  values.append(res)
 out={}
 for key,mode in product('AB','OTS'):
  pick=[(i,s)for i,(b,s,n,L)in enumerate(rows) if (key=='A'or b) and (mode=='O'or mode=='T'and n<=2 or mode=='S'and s==106)]
  report=[]
  for j in range(len(WEIGHTS131)):
   good=[s for i,s in pick if values[i][j]==1]
   report.append([len(pick),sum(values[i][j]>=0 for i,s in pick),len(good),min(good,default=-1)])
  out[key+mode]=report
 return [prior.fp(values),out]
def toys131():
 rng=random.Random(1131)
 def parts(u,v,d,w):
  for p in combinations(range(1,len(v)),len(u)-1):
   out=[v[i:j]for i,j in zip([0,*p],[*p,len(v)])]
   if all(d<=len(g)<=w for g in out):yield out
 n=cnt=0
 for U in [((0,1),(0,1)),((0,1,2),(2,1,0)),((0,1,2),(3,2)),((0,1),(2,3)),((0,0),(1,2))]:
  for d,w in [(1,2),(1,9),(2,3),(3,9)]:
   for _ in range(24):
    V=[''.join(rng.choices('ab',k=rng.randrange(1,11))) for u in U]
    target=-1
    for a in product(*(parts(u,v,d,w)for u,v in zip(U,V))):
     seen={};valid=1
     for u,b in zip(U,a):
      for c,val in zip(u,b):
       if seen.setdefault(c,val)!=val:valid=0
     target=max(target,valid);cnt+=1
    assert solve131(U,V,d,w)==target
    n+=1
 return [n,cnt]

def audit131(p,s):
 assert prior.fp(p)=='737b4c554ac9e52e3ae25caf7e9315ad52bd0d1bdd7837462b96f3a60f62f7e7'
 assert prior.fp(s)=='a7c1a90d1ac5dc5077b0cfa83f6f4bcd56d6b8fc0a3ea682779840557072089e'
 assert len(s[1])==6 and p[4]==[87,8]
 assert [x[1]for x in s[1]['AO']]==p[-1]
 for label,t in s[1].items():
  assert len(t)==8
  for i,(n,g,k,a)in enumerate(t):
   assert n>=g>=k>=0 and (a<0)==(k==0)
   if label[0]=='B':assert k<=s[1]['A'+label[1]][i][2]
   if i>=2:assert k<=t[i-2][2] and g<=t[i-2][1]
   if i%2:assert k>=t[i-1][2] and g>=t[i-1][1]
 assert [x[2] for x in s[1]['AS']]==[0,1,0,0,0,0,0,0]
 assert [x[2] for x in s[1]['AO']]==[2,298,0,0,0,0,0,0]
def main():
 assert toys131()==[480,5485]
 if sys.argv[1:]==['--toys']:
  print('Bounded full partitions checked.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit131(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('Cohorts, cross-checks and length conditions verified.');return
 assert len(sys.argv)==4,'use LOCAL_TWO_LINES BLAR_44 BLAR_236'
 h,r=(x.strip()for x in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines()if x.strip())
 h2,t=(Path(x).read_text(encoding='utf-8').strip()for x in sys.argv[2:4])
 args,z=prepare131(h,r,h2,t)
 assert z==p and prepare131(h,r,h2,t)==(args,p)
 assert score131(*args)==s
 print('All paired source and aggregate checks passed.')
if __name__=='__main__':main()

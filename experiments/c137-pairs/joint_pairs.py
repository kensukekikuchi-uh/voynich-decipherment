"""Aggregate checks and offline source replay. No downloading or writes."""
from pathlib import Path
import hashlib,sys,json,importlib.util,random
from itertools import product
assert __debug__
src=Path(__file__).resolve().parents[1]/"c134-boundaries/boundaries.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="6155758925ac7ad6e4b9bb41164ea3c6987e3d4e8e110452b7c59a3739d1d160"
spec=importlib.util.spec_from_file_location("_verified137b134",src)
b134=importlib.util.module_from_spec(spec)
spec.loader.exec_module(b134)
fp,digest,ser,tags=b134.fp,b134.digest,b134.ser,b134.tags
input99=b134.prev.input99

from collections import Counter
from itertools import combinations,permutations,accumulate
from functools import lru_cache
from bisect import bisect_left,bisect_right
import re,random
PRE={"ITBC":[5,36],"ITBD":[5,36],"ITRC":[9,60],"ITRD":[9,60],"RFBC":[5,36],"RFBD":[5,36],"RFRC":[13,58],"RFRD":[13,57],"ZLBC":[5,36],"ZLBD":[5,34],"ZLRC":[14,57],"ZLRD":[11,58]}
def labels137(R,B):
 assert digest(R.encode())=='232abae355785b2af5f722c48160ab1db0f21da637061f5fb6ccf825baf3c290'
 assert digest(B.encode())=='184790d2bd967be375c125c3044616343857b3acba4a2d486fe3398d8bc447bd'
 target=[c for c in R if c not in '主令气' and R.count(c)==B.count(c)==1]
 assert len(target)==8
 ids={};L=[];where=[]
 for Z in [R.split('主'),re.split('[主令气]',B)]:
  zips={}
  for gi,g in enumerate(Z):
   part=[]
   for j,c in enumerate(g):
    if c in target:zips[c]=(gi,j)
    q=c if c in target else len(ids)
    part.append(ids.setdefault(q,len(ids)))
   L.append(part)
  where.append(tuple(zips[c]for c in target))
 assert fp(L)=='4db2e59bf30bb56dcef372c539796852e799ea149c2b14dc66bef7c7d7ac7324'
 assert where==positions137(L)
 return L
def positions137(L):
 assert fp(L)=='4db2e59bf30bb56dcef372c539796852e799ea149c2b14dc66bef7c7d7ac7324'
 cnt=Counter(y for g in L for y in g)
 aim=sorted(x for x,k in cnt.items() if k==2)
 assert len(aim)==8 and len(cnt)==95
 z=[]
 for half in (L[:9],L[9:]):
  Z={c:(g,i) for g,u in enumerate(half)for i,c in enumerate(u)if c in aim}
  z.append(tuple(Z[c]for c in aim))
 return z
def prep137(raw,L):
 data,check=b134.prep134(raw)
 assert fp(check)=='b38f1fc8ad0a7ef8d5ea6978bd114aa997b08aa1cb924b299500c993059a4f6a'
 address=positions137(L)
 book,_=b134.prev.prev.replayB(raw)
 ready={};pre={}
 for v in tags:
  for kind in 'CD':
   key=v+kind;ready[key]=[];pre[key]=[]
   for case,ids in zip('RB',address):
    k=v+case+kind
    (n,lens,h,poss,top),=data[k]
    marks,=[q for s,q in poss if s==top]
    cuts=tuple(accumulate(lens,initial=0))
    e,u=b134.evaluator134(n,cuts,h)(marks)
    assert [e,u]==PRE[k]
    page,j,_,_,_=b134.FRAME134[case]
    seq,=[t for a,g in book[v+'L0']if a==page for s,f,t in b134.prev.prev.bseg(g) if g[s][0]==j and len(t)==n]
    assert len(seq)==n
    info=[]
    for (a,b),z in zip(b134.gaps134(n,marks),h):
     info.append((a,b,z))
    ready[key].append((seq,cuts,info,ids))
    pre[key].append([n,seq.count('#'),len(lens),e,u,fp(marks),fp(ids)])
 return ready,pre
# In each fixed marker gap: all spellings of one designated unit.
# A value (d,l) is extra edits, then lost intact words.
def spelling137(seq,cuts,a,b,h,i):
 prev=b134.local134(a,b,h,cuts)
 assert prev is not None
 loc=set(cuts)
 W=set(zip(cuts,cuts[1:]))
 post=h-1-i
 D={}
 @lru_cache(None)
 def box(x,y,j):
  if j==0:
   assert x==y
   return 0,0
  return b134.local134(x,y,j,cuts)
 for c in (range(a+i,b-post)if i else (a,)):
  if c>=b-post:continue
  lv,lu=box(a,c,i)
  for z in (range(c+1,b-post+1)if post else (b,)):
   rv,ru=box(z,b,post)
   gone=bisect_left(cuts,z)-bisect_right(cuts,c)
   add=int(c>a and c not in loc)+int(z<b and z not in loc)
   d=lv+rv+gone+add-prev[0]
   l=prev[1]-(lu+ru+int((c,z)in W))
   assert d>=0 and d%2==0 and l>=0
   t=seq[c:z]
   if t not in D or (d,l)<D[t]:D[t]=(d,l)
 assert D and min(D.values())==(0,0)
 return D
def join137(A,B):
 return min(((A[t][0]+B[t][0],A[t][1]+B[t][1])for t in A.keys()&B.keys()),default=(-1,-1))
def reduction137(M,r,b):
 n=len(M)
 # d per gap pair, choose largest in each pair, then maximum disjoint matching weight
 @lru_cache(None)
 def optimum(edges):
  if not edges:return 0
  i=edges[0][0]
  rem=tuple(e for e in edges if e[0]!=i)
  return max([optimum(rem)]+[w+optimum(tuple(e for e in rem if e[1]!=j))for t,j,w in edges if t==i])
 def emit(perm):
  v=[M[i][j]for i,j in enumerate(perm)]
  x=sum(d==0 for d,l in v);y=v.count((0,0));z=v.count((-1,-1))
  if z:return [x,y,z,-1]
  e={}
  for i,j in enumerate(perm):
   if v[i][0]>0:
    t=(r[i],b[j]);e[t]=max(e.get(t,0),v[i][0])
  edges=tuple((i,j,w) for (i,j),w in sorted(e.items()))
  return [x,y,z,optimum(edges)]
 P=[emit(p) for p in permutations(range(n))]
 optimum.cache_clear()
 base=P[0];allv=[t for row in M for t in row]
 H=[Counter(r[i]for r in P)for i in [0,1]]
 summary=[fp(M),fp(P),base,sum(d==0 for d,l in allv),allv.count((0,0)),allv.count((-1,-1)),
   [H[0][i]for i in range(n+1)],[H[1][i]for i in range(n+1)],sum(v[2]==0 for v in P),sum(0<=v[3]<=base[3]for v in P)if base[3]>=0 else -1,max(v[0]for v in allv)]
 return summary
def score137(data):
 out={}
 for key,(r,b)in data.items():
  def allsets(info):
   seq,C,gaps,ids=info
   return [spelling137(seq,C,*gaps[g],i)for g,i in ids]
  A=allsets(r);B=allsets(b)
  M=[[join137(w,v)for v in B]for w in A]
  out[key]=reduction137(M,[g for g,i in r[-1]],[g for g,i in b[-1]])
 return out
def toys137():
 R=random.Random(812137);cases=0
 for n in range(1,10):
  for _ in range(75):
   C=tuple([0]+[k for k in range(1,n)if R.randrange(2)]+[n])
   seq=''.join(R.choice('xy#')for _ in range(n))
   a,b=sorted(R.sample(range(n+1),2))
   h=R.randrange(1,b-a+1)
   A=set(C)&set(range(a+1,b));W=set(zip(C,C[1:]))
   for i in range(h):
    got=spelling137(seq,C,a,b,h,i)
    ref={}
    for u in combinations(range(a+1,b),h-1):
     v=(a,)+u+(b,)
     K=seq[v[i]:v[i+1]]
     val=(len(set(u)^A),-len(set(zip(v,v[1:]))&W))
     ref[K]=min(ref.get(K,val),val)
    e,w=min(ref.values())
    assert {t:(d-e,l-w)for t,(d,l) in ref.items()}==got;cases+=1
 assert join137({'x':(0,1),'y':(4,0)},{'x':(0,3),'y':(0,0)})==(0,4)
 assert join137({'x':(0,0)},{'z':(0,0)})==(-1,-1)
 for n in range(1,7):
  r,b=[[R.randrange(3)for i in range(n)]for j in (1,2)]
  M=[[R.choice([(-1,-1),(0,0),(0,1),(2,3),(6,2)]) for _ in range(n)]for _ in range(n)]
  P=[]
  for p in permutations(range(n)):
   v=[M[i][j]for i,j in enumerate(p)];z=v.count((-1,-1))
   hi=-1
   if not z:
    for mask in range(1<<n):
     ii=[i for i in range(n)if mask>>i&1]
     if len(ii)==len({r[i] for i in ii})==len({b[p[i]]for i in ii}):
      hi=max(hi,sum(v[i][0]for i in ii))
   P.append([sum(d==0 for d,l in v),v.count((0,0)),z,hi])
  assert reduction137(M,r,b)[1]==fp(P)
 return cases

def audit137(p,s):
 assert fp(p)=='937a6f94c1e43888427a87f87e6878804ca19991b0ba748ff8958fed90717066' and fp(s)=='573d23a5a0cb001d2f5870f96195d743afcce16cb2f49cfe0b339b7b19552078'
 assert set(p)==set(s)=={v+k for v in tags for k in 'CD'}
 for k,(R,B) in p.items():
  for q,l in zip((R,B),'RB'):
   assert q[3:5]==PRE[k[:-1]+l+k[-1]]
  h,g,a,r,t,u,z,Z,n,b,m=s[k]
  assert len(h)==len(g)==64
  assert sum(z)==sum(Z)==40320 and len(z)==len(Z)==9
  assert 0<=a[1]<=a[0]<=8-a[2]<=8 and (a[3]<0)==(a[2]>0)
  assert 0<=t<=r<=64-u<=64 and sum(i*q for i,q in enumerate(z))==5040*r and sum(i*q for i,q in enumerate(Z))==5040*t
  if b!=-1:assert 1<=b<=n<=40320 and a[3]%2==0
def main():
 assert toys137()==1144
 if sys.argv[1:]==['--toys']:
  print('Local exhaustive comparisons and disjoint matching tests passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit137(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('Six matrices and permutation marginal identities checked.');return
 assert len(sys.argv)==4,'use IVTFF_DIR ROOSTER_HAN_FILE BEE_HAN_FILE'
 raw={v:(Path(sys.argv[1])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 L=labels137(*(Path(f).read_text(encoding='utf-8').rstrip('\r\n')for f in sys.argv[2:]))
 ready,pr=prep137(raw,L)
 assert pr==p and prep137(raw,L)==(ready,p)
 assert score137(ready)==s
 print('All six paired diagnostics reproduced.')
if __name__=='__main__':main()

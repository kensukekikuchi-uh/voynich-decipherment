"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c111-c113-assignment/coverage.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="7b431362204fe25e27f52fc87e29169f89c26fa7f4c83c2a61dafc603fdbf386"
spec=importlib.util.spec_from_file_location("_verified121",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
tags=prev.tags
pre113=prev.pre113
edges111=prev.edges111
splitG=prev.splitG
prep102B=prev.prep102B
direct113=prev.direct113
# Order-preserving matching, with and without address slots for errors.
import numpy as np

def pre119(raw,prior):
 X,entries,strings,old=pre113(raw,prior)
 assert len(entries)==359
 assert list(map(splitG,entries))==list(prep102B(raw)[0]['W1'])
 return X,entries,strings,[fp(old),fp(entries),{k:fp(s)for k,s in strings.items()}]

# Within-volume randomization; only the strict all-slots recurrence is needed.
def ranks121(vols=(117,120,122),trials=200):
 K=sum(vols)
 out=[list(range(K))]
 for r in range(1,trials):
  dig=[hashlib.sha256(('C121-Q/'+str(r)+'/'+str(j)).encode('ascii')).digest() for j in range(K)]
  assert len(set(dig))==K
  a=[];i=0
  for v in vols:
   a.extend(sorted(range(i,i+v),key=dig.__getitem__));i+=v
   assert set(a[i-v:i])==set(range(i-v,i))
  out.append(a)
 assert len({tuple(p)for p in out})==trials
 return out
def reward121(L,M,K):
 E=list(edges111(L));R=sum(L);size=(K+7)//8
 G=np.full((7,R+1,K),-2000,dtype=np.int16)
 assert len(E)==len(M)
 for i,(a,b) in enumerate(E):
  assert 0<=M[i]<1<<K and 1<=b-a<=7
  G[b-a-1,b]=np.unpackbits(np.frombuffer(M[i].to_bytes(size,'little'),np.uint8),bitorder='little')[:K]
 return G
def strict121(G,p,N):
 R=G.shape[1]-1;K=G.shape[2];B=K-N+1
 assert sorted(p)==list(range(K))and N<=K<1000 and N<=R
 P=np.take(G,p,axis=2);null=-2000
 a=np.full((R+1,B),null,dtype=np.int16);a[0]=0
 z=np.empty_like(a)
 for d in range(N):
  z.fill(null)
  lo=max(d,R-7*(N-d))
  hi=min(7*d+1,R-(N-d)+1)
  for j in range(1,8):
   t=min(hi,R-j+1)
   if lo>=t:continue
   u=slice(lo+j,t+j)
   np.maximum(z[u],a[lo:t]+P[j-1,u,d:d+B],out=z[u])
  v=z[max(d+1,R-7*(N-d-1)):min(7*(d+1)+1,R-(N-d-1)+1)]
  np.maximum.accumulate(v,axis=1,out=v)
  a,z=z,a
 # Unreachable states and inadmissible jumps lose at least 2000;
 # fewer than 1000 unit additions cannot elevate one to 0.
 t=a[-1].tolist()
 assert 0<=t[0]<=t[-1]<=N and sorted(t)==t
 return [-1]*N+t
def stat121(x):
 rest=sorted(x[1:]);v=x[0]
 return [v,rest[0],rest[len(rest)//2],rest[-1],sum(rest),rest.count(v),sum(y>=v for y in x)]
def pre121(raw,prior,old):
 X,entries,strings,p=pre119(raw,prior)
 assert fp(p)=='fdb56cd307c61d49e936c321b3b3db81df6e3da2ff0c2ed241f58bb5a2719b16'
 P=ranks121();a={};o={}
 for t in tags:
  k='W1'+t+'V18';a[t]=X[k];g=reward121(*a[t],359)
  for ch,pi in zip('+-',[P[0],P[0][::-1]]):
   v=strict121(g,pi,330)
   o[k+ch]=[v[-1],fp(v)]
 assert o==old
 return a,[fp(p),fp(P),o]
def score121(a,old):
 out={};P=ranks121()
 for t,(L,M) in a.items():
  g=reward121(L,M,359)
  rows=[]
  for i,p in enumerate(P):
   pair=[strict121(g,q,330)for q in (p,p[::-1])]
   if i==0:
    for ch,u in zip('+-',pair):assert [u[-1],fp(u)]==old['W1'+t+'V18'+ch]
   rows.append(pair)
  s=[[u[-1],v[-1]]for u,v in rows]
  x,y=map(stat121,zip(*s));z=stat121([u-v for u,v in s])
  out[t]=[fp(rows),fp(s),x,y,z,[x[-1]<=2,z[-1]<=2]]
 return out
def toy121():
 import itertools
 P=ranks121();assert P==ranks121()
 assert stat121([1,1,0,2])==[1,0,1,2,3,1,3]
 rng=random.Random(121)
 cases=tests=0
 for L,N,K in (([3],2,4),([2,3],3,5),([4,1,2],5,6),([7,2],3,4)):
  E=list(edges111(L))
  def split(a,d):
   if d==0:
    if a==sum(L):yield ()
    return
   for i,(x,b)in enumerate(E):
    if a==x:
     for rest in split(b,d-1):yield (i,)+rest
  cuts=list(split(0,N));assert cuts
  orders=[list(q)for q in itertools.permutations(range(K))]
  rng.shuffle(orders)
  for M in ([0]*len(E),[(1<<K)-1]*len(E),[rng.randrange(1<<K)for i in E]):
   g=reward121(L,M,K)
   for p in orders[:8]+[list(range(K)),[0]+list(range(K-1,0,-1))]:
    for q in (p,p[::-1]):
     v=strict121(g,q,N)
     z=[-1]*(K+1)
     for m in range(N,K+1):
      for cuts0 in cuts:
       for seq in itertools.combinations(q[:m],N):
        z[m]=max(z[m],sum((M[i]>>s)&1 for i,s in zip(cuts0,seq)));tests+=1
     assert z==v
     cases+=1
 return [fp(P),cases,tests]
def audit121(p,s):
 assert p[:2]==['fdb56cd307c61d49e936c321b3b3db81df6e3da2ff0c2ed241f58bb5a2719b16',fp(ranks121())]
 assert set(s)==set(tags)
 for k,(a,b,x,y,z,f)in s.items():
  assert len(a)==len(b)==64
  assert [x[0],y[0]]==[p[2]['W1'+k+'V18'+c][0] for c in '+-']
  assert z[0]==x[0]-y[0]and z[4]==x[4]-y[4]
  for j,(obs,lo,med,hi,total,ties,ge)in enumerate((x,y,z)):
   assert lo<=med<=hi and lo*199<=total<=hi*199
   assert 0<=ties<ge<=200
   assert (-330 if j==2 else 0)<=lo<=hi<=330
   assert (lo>=obs)==(ge==200)and (hi<obs)==(ge==1)
   assert (obs<=med)==(ge>=101)
  assert f==[x[-1]<=2,z[-1]<=2]
def main():
 assert toy121()==["884429d368d10124083fa2d79f26e365182358fcb75a2782f43156326b80baa8",240,8520]
 if sys.argv[1:]==['--toys']:
  print('Permutation and exhaustive checks passed.');return
 p,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit121(p,s)
 if sys.argv[1:]==['--aggregates']:
  print('Recorded strict order arithmetic passed.');return
 assert len(sys.argv)==3,'arguments: HTML_PATH IVTFF_DIR or --toys, --aggregates'
 prior=(prev.src.parent/'expected-b.jsonl').read_bytes()
 assert hashlib.sha256(prior).hexdigest()=='5ca314e1fdea95970ffbc62301b739ee26747bdf37879a4b39d858edd17ec16c'
 prior={k:v[0]for k,v in json.loads(prior.splitlines()[1]).items()if k.startswith('W1')and k.endswith('18')}

 orders=Path(__file__).resolve().parents[1]/'c119-order/expected.jsonl'
 assert hashlib.sha256(orders.read_bytes()).hexdigest()=='767ab269b9204249d59ed22258491a1bd272964a222ff4acad01e225a59a0012'
 old={k:[v[2],v[7]] for k,v in json.loads(orders.read_bytes().splitlines()[1]).items()if k[4]=='V'}
 raw=prev.prev.source();a,p0=pre121(raw,prior,old)
 assert p0==p and pre121(raw,prior,old)==(a,p)
 assert score121(a,old)==s
 print('All profile digests, ranks and thresholds matched.')
if __name__=='__main__':main()

"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c111-c113-assignment/coverage.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="7b431362204fe25e27f52fc87e29169f89c26fa7f4c83c2a61dafc603fdbf386"
spec=importlib.util.spec_from_file_location("_verified119",src)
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

def order119(L,M,K,N,reverse=False):
 E=list(edges111(L));R=sum(L);B=K-N+1;null=-4000
 assert len(E)==len(M)and 0<N<=K<=8192 and R>=N
 ix={edge:i for i,edge in enumerate(E)}
 # Zero or one reward, not a score for the identity of a character.
 reward={j:np.zeros((R+1-j,K),dtype=np.int16)for j in range(1,min(7,R)+1)}
 valid={j:np.zeros(R+1-j,dtype=bool)for j in reward}
 length=(K+7)//8
 masks=np.unpackbits(np.frombuffer(b''.join(m.to_bytes(length,'little')for m in M),np.uint8).reshape(-1,length),
                     axis=1,bitorder='little')[:,:K]
 if reverse:masks=masks[:,::-1]
 for i,(a,b)in enumerate(E):
  valid[b-a][a]=True;reward[b-a][a,:]=masks[i]
  assert sum(int(z)<<j for j,z in enumerate(masks[i,::-1]if reverse else masks[i]))==M[i]
 F=np.full((R+1,K+1),null,dtype=np.int16);F[0,:]=0
 S=F[:,:B].copy()
 # F's increments in source prefix size are zero or one; record only those for replay.
 saved=[]
 def keep():
  validrow=F[:,0]>=0
  assert np.array_equal(validrow,S[:,0]>=0)
  assert not np.any((F[:,0]!=0)&validrow)
  df=np.diff(F,axis=1)
  assert df.min()>=0 and df.max()<=1
  saved.append((np.packbits(df,axis=1,bitorder='little'),S.copy()))
 keep()
 for d in range(1,N+1):
  A=np.full_like(F,null);T=np.full_like(S,null)
  # After d-1 segments, at least d-1 rows are consumed; at most 7*(d-1).
  lo=d-1
  for j,w in reward.items():
   high=min(7*lo+1,R-j+1)
   if high<=lo:continue
   src=slice(lo,high);dest=slice(lo+j,high+j);bad=~valid[j][src]
   cand=F[src,:K]+w[src,:]
   np.maximum(cand,F[src,1:],out=cand)
   cand[bad,:]=null
   np.maximum(A[dest,1:],cand,out=A[dest,1:])
   np.maximum(A[dest,0],np.where(bad,null,F[src,0]),out=A[dest,0])
   z=S[src]+w[src,d-1:d-1+B];z[bad,:]=null
   np.maximum(T[dest],z,out=T[dest])
  np.maximum.accumulate(A,axis=1,out=A)
  np.maximum.accumulate(T,axis=1,out=T)
  A[A<0]=null;T[T<0]=null
  assert (T<=A[:,d:d+B]).all()
  F=A;S=T;keep()
 finalF=F[-1].tolist();finalS=[-1]*N+S[-1].tolist()
 assert min(finalF)>=0 and min(finalS[N:])>=0
 def get(d,r,strict):
  packed,full=saved[d]
  if full[r,0]<0:return None
  if strict:return [-1]*d+full[r,:].tolist()
  z=int.from_bytes(packed[r].tobytes(),'little')
  return [(z&((1<<j)-1)).bit_count()for j in range(K+1)]
 def recover(strict):
  r=R;k=K;result=[]
  for d in range(N,0,-1):
   q=get(d,r,strict);value=q[k]
   assert 0<=value<=d
   while k and q[k-1]==value:k-=1
   for a in range(r-1,max(-1,r-8),-1):
    i=ix.get((a,r))
    if i is None:continue
    prev=get(d-1,a,strict)
    if prev is None:continue
    if not strict and prev[k]==value:
     result.append((i,-1));break
    if k and (not strict or k>=d):
     p=K-k if reverse else k-1
     ok=M[i]>>p&1
     if (ok or strict) and prev[k-1]+ok==value:
      result.append((i,p));k-=1;break
   else:raise AssertionError('no predecessor')
   r=a
  assert not r
  result.reverse()
  assert len(result)==N
  return result
 return finalF,finalS,recover(False),recover(True)

def verify119(L,M,N,K,rev,picks,strict,entries=None,texts=None,mode=None):
 E=list(edges111(L));last=-1;nextrow=score=0;records=[]
 for i,j in picks:
  a,b=E[i];assert a==nextrow
  records.append([a,b-a,j]);nextrow=b
  if j<0:
   assert not strict and j==-1;continue
  k=K-1-j if rev else j
  assert last<k<K;last=k
  ok=bool((M[i]>>j)&1)
  if entries is not None:assert direct113(entries[j],texts[i],mode)==ok
  assert ok or strict
  score+=ok
 assert nextrow==sum(L)and len(picks)==N
 return score,fp(records)
def score119(X,entries,strings,pre):
 out={};N=330;K=len(entries)
 for k,(L,M)in sorted(X.items()):
  H=329 if k=='W1ITV18'else N
  for char in '+-':
   rev=char=='-'
   F,S,a,b=order119(L,M,K,N,rev)
   f,x=verify119(L,M,N,K,rev,a,False,entries,strings[k[2:4]],k[4])
   s,y=verify119(L,M,N,K,rev,b,True,entries,strings[k[2:4]],k[4])
   assert S[-1]==s<=f==F[-1]<=H
   assert all(-1<=t<=w<=N for w,t in zip(F,S))
   out[k+char]=[H,f,s,H-f,f-s,H-f>29,fp(F),fp(S),x,y]
 return out
def toys119():
 from itertools import combinations
 rng=random.Random(119);nx=checks=0;strictloss=either=0
 for L in ([1],[1,1],[3],[3,1],[2,3],[1,2,1],[8]):
  E=list(edges111(L));R=sum(L)
  for N in range(sum((n+6)//7 for n in L),min(R,4)+1):
   for j in range(5):
    K=N+j%3
    M=[rng.randrange(1<<K)for _ in E]
    if j==0:M=[0]*len(E)
    if j==1:M=[(1<<K)-1]*len(E)
    if j==3:M=[1]*len(E)
    def paths(i,z):
     if len(z)==N:
      if i==R:yield z
      return
     for t,(a,b)in enumerate(E):
      if i==a:yield from paths(b,z+[t])
    allpaths=list(paths(0,[]))
    for rev in (False,True):
     F,S,a,b=order119(L,M,K,N,rev);nx+=1
     assert verify119(L,M,N,K,rev,a,False)[0]==F[-1]
     assert verify119(L,M,N,K,rev,b,True)[0]==S[-1]
     def ok(i,p):return M[i]>>(K-1-p if rev else p)&1
     for q in range(K+1):
      s=-1;f=0
      for path in allpaths:
       for size in range(min(q,N)+1):
        for sel in combinations(path,size):
         for seq in combinations(range(q),size):
          h=sum(ok(i,p)for i,p in zip(sel,seq))
          f=max(f,h);checks+=1
          if size==N:s=max(s,h)
      assert s==S[q]and f==F[q]
     strictloss+=S[-1]<F[-1];either+=S[-1]==F[-1]
 assert strictloss and either
 return [nx,checks,strictloss,either]

def audit119(s):
 assert set(s)=={'W1'+t+m+'18'+r for t in tags for m in 'VU' for r in '+-'}
 for k,z in s.items():
  h,f,g,a,b,gate,*sha=z
  assert h==(329 if k[:-1]=='W1ITV18'else 330)
  assert 0<=g<=f<=h and a==h-f and b==f-g and gate==(a>29)
  assert all(len(x)==64 for x in sha) and len(sha)==4
  if k[4]=='U':
   v=s[k[:4]+'V'+k[5:]]
   assert v[1]<=f and v[2]<=g

def main():
 assert toys119()==[160,118648,3,157]
 if sys.argv[1:]==['--toys']:
  print('Tiny order and slot checks passed.');return
 p,a,b=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 for old in (a,b):audit119(old)
 assert all(a[k][:8]==b[k][:8]for k in a)
 if sys.argv[1:]==['--aggregates']:
  print('All recorded arithmetic and final-vector digests agree.');return
 assert len(sys.argv)==3,'arguments: HTML_PATH IVTFF_DIR or --toys, --aggregates'
 prior=(prev.src.parent/'expected-b.jsonl').read_bytes()
 assert hashlib.sha256(prior).hexdigest()=='5ca314e1fdea95970ffbc62301b739ee26747bdf37879a4b39d858edd17ec16c'
 prior={k:v[0]for k,v in json.loads(prior.splitlines()[1]).items()if k.startswith('W1')and k.endswith('18')}
 raw=prev.prev.source();args=pre119(raw,prior)
 assert pre119(raw,prior)==args and args[-1]==p
 fresh=score119(*args);audit119(fresh)
 assert all(fresh[k][:8]==a[k][:8]for k in a)
 print('Twelve order maxima and endpoint profiles matched; all witnesses verified.')
if __name__=='__main__':main()

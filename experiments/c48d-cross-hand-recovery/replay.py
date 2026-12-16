"""C48-D: Recover anonymous transcription units across disjoint hands and lengths."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 2:
    raise SystemExit('replay.py INPUTS')
R = Path(sys.argv[1])

def h5(x):
    return hashlib.sha256(x.encode('ascii') if isinstance(x, str) else x).hexdigest()

def stable(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n'
FNS = {'ZL': 'ZL3b-n.txt', 'IT': 'structure/IT2a-n.txt', 'RF': 'calendar/RF1b-er.txt'}
for e, h in zip(FNS, ['bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc', '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5', 'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2']):
    assert h5((R / FNS[e]).read_bytes()) == h
import os, unicodedata as ud, zipfile
import xml.etree.ElementTree as xml

def src22(ed, cut):
    blocks = []
    last = None
    for row in (R / FNS[ed]).read_text().splitlines():
        if not row.startswith('<'):
            continue
        m = re.match('^<(f\\d+[rv]\\d*)[.]([^.,]+),.P0>(.*)', row)
        if not m:
            last = None
            continue
        f, n, y = m.groups()
        toks = [t for t in re.split('[.\\s]+', re.sub('<[^>]*>', '', re.sub('<[-~]>', '.', y))) if t]
        for j, w in enumerate(toks, 1):
            p = w if re.fullmatch('[a-z]+', w) else None
            if p is None and cut:
                last = None
                continue
            if last != f:
                blocks.append([])
                last = f
            blocks[-1].append((f + '.' + n + '.w' + str(j), p))
    return blocks

def letters(w):
    return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|[a-z]', w))
H = {}
for ln in (R / 'ZL3b-n.txt').read_text().splitlines():
    a = re.match('^<(f\\d+[rv]\\d*)>\\s+<!', ln)
    if a:
        H[a[1]] = dict(re.findall('\\$(\\w)=([\\w?@]+)', ln))
import itertools
def substr38(w,d):
 if d=='R':return tuple(w)
 if d=='G':return letters(w)
 if d=='P':return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|iiin|iin|in|eee|ee|[a-z]',w))
 raise ValueError
def mat38(txt,K):
 m=len(K);i={c:j for j,c in enumerate(K)}
 tab=[[0]*(m+1)for _ in range(m+1)]
 for y in txt:
  assert y and all(x not in ('^','$')for x in y)
  a=0
  for x in y:
   b=i.get(x)
   if a is not None and b is not None:tab[a][b]+=1
   a=b+1 if b is not None else None
  if a is not None:tab[a][m]+=1
 return tab
def extract38(T,Y):
 f=Counter(x for w in T for x in w)
 K=sorted(f,key=lambda c:(-f[c],c))[:10]
 assert len(K)==len(set(K))==10
 X=mat38(T,K)
 Z=sorted(set(Y)-set(T))
 S=set(K);h=[w for w in Z if len(w)>=3 and set(w)<=S]
 result=[len(T),len(Y),len(Z),len(h),h5(stable(T)),h5(stable(Y)),h5(stable(K)),h5(stable(X)),sum(sum(x)for x in X)]
 return K,X,h,result

def input48():
 for s in FNS:
  raw=[(H[p.split('.')[0]]['H'],w)for b in src22(s,True)for p,w in b]
  for mode in 'RGP':
   row=[(c,substr38(w,mode))for c,w in raw]
   for a,b in itertools.permutations('123',2):
    for x in [1,0]:
     ref=[w for c,w in row if c==a and len(w)%2!=x]
     train=[w for c,w in row if c==b and len(w)%2==x]
     hold=[w for c,w in row if c==b and len(w)%2!=x]
     K,X,h0,N=extract38(train,hold)
     refset=set(ref)
     h=[w for w in h0 if w not in refset]
     assert set(refset).isdisjoint(train) and set(h).isdisjoint(refset) and set(h).isdisjoint(train)
     yield s+mode+a+b+str(x),ref,train,hold,K,X,h,[len(ref)]+N[:4]+[len(h)]

import numpy as np
def floor38(a,b):
 assert a>0 and b>0
 p=pow(a,64);q=pow(b,64)
 n=p.bit_length()-q.bit_length()
 if p<<max(-n,0)< q<<max(n,0):n-=1
 assert p<<max(-n,0)>=q<<max(n,0) and p<<max(-n-1,0)<q<<max(n+1,0)
 return n
def latin38(tab):
 n=len(tab)
 col=[sum(y)for y in zip(*tab)]
 return [[floor38((x+1)**2,(sum(row)+n)*(col[b]+n)) for b,x in enumerate(row)]for row in tab]
def direct38(X,S,t):
 k=len(t)
 u=(0,)+tuple(i+1 for i in t);v=tuple(t)+(len(S)-1,)
 return sum(c*S[u[i]][v[j]]for i,row in enumerate(X)for j,c in enumerate(row))
def decomp38(X,S,order,cycles=22):
 k,q=len(X)-1,len(S)-1
 assert 1<=k<=q and X[0][k]==0
 B=np.asarray(S,dtype=np.int64)
 root=B[1:,:q]
 V=np.asarray([X[0][i]*B[0,:q]+X[i+1][k]*B[1:,q]+X[i+1][i]*np.diag(root)for i in order])
 P={}
 for ia,i in enumerate(order):
  for ja,j in enumerate(order):
   if ia>=ja:continue
   mat=X[i+1][j]*root+X[j+1][i]*root.T
   if X[i+1][j]+X[j+1][i]==0:continue
   assert int(np.abs(mat).max())<10**10
   np.fill_diagonal(mat,-10**12)
   P[ia,ja]=mat
 # Dual decomposition: preserve the exact score of every injective assignment.
 # Equalize each unary and each pair max-marginal by integer transfers only.
 if q>1:
  for _ in range(cycles):
   for (i,j),W in P.items():
    a=(W.max(axis=1)-V[i])//2
    V[i]+=a;W-=a[:,None]
    b=(W.max(axis=0)-V[j])//2
    V[j]+=b;W-=b[None,:]
 J=[np.zeros((q,k-i-1,q),dtype=np.int64)for i in range(k)]
 for (i,j),W in P.items():
  # Bring each residual <=0, leaving at least one tight alternative per row/column.
  c=W.max(axis=1);V[i]+=c;W-=c[:,None]
  d=W.max(axis=0);V[j]+=d;W-=d[None,:]
  assert W.max()==0
  J[i][:,j-i-1,:]=W
 assert int(np.abs(V).max())<10**11
 for A in J:
  assert (A.max(initial=0)<=0 and int(np.abs(A).max(initial=0))<10**13)
  A[np.arange(q),:,np.arange(q)]=-10**13
 return V,J
def order38(X):
 k=len(X)-1
 def pair(i,j):return X[i+1][j]+X[j+1][i]
 o=[]
 while len(o)<k:
  def score(i):return 2*sum(pair(i,j)for j in o)+sum(pair(i,j) for j in range(k) if i!=j)+X[i+1][i]+X[0][i]+X[i+1][k]
  o.append(max((i for i in range(k)if i not in o),key=lambda i:(score(i),-i)))
 return o
def solve38(X,S):
 k=len(X)-1;q=len(S)-1
 order=order38(X)
 inv=tuple(order.index(j)for j in range(k))
 V,J=decomp38(X,S,order)
 nodes=0;best=None;ties=[]
 def visit(pref,d,R,g):
  nonlocal ties,best,nodes
  nodes+=1
  if d==k-1:
   bound=int(R[0].max())+g
   if best is None or bound>best:best=bound;ties=[]
   if bound==best:
    for a in np.flatnonzero(R[0]==bound-g):
     sol=pref+(int(a),)
     z=tuple(sol[i]for i in inv)
     assert len(set(z))==k and direct38(X,S,z)==bound
     ties.append(z)
   return
  # All q next assignments in one batch. A reused output incurs >10^13 penalty.
  Q=J[d]+R[None,1:,:]
  G=R[0]+g
  bounds=Q.max(axis=2).sum(axis=1)+G
  for a in (-bounds).argsort():
   if best is not None and bounds[a]<best:break
   if int(a) in pref:continue
   visit(pref+(int(a),),d+1,Q[a],int(G[a]))
 visit((),0,V,0)
 assert ties and len(set(ties))==len(ties)
 return best,sorted(ties),nodes
def toy38():
 import random
 outcomes=[]; nvisited=0
 for q in range(1,8):
  for k in range(1,q+1):
   for seed in range(6):
    r=random.Random(seed+7*q+31*k)
    X=[[r.randrange(1+seed)for _ in range(k+1)]for _ in range(k+1)]
    X[0][-1]=0
    S=[[-r.randrange(2+seed*seed)for _ in range(q+1)]for _ in range(q+1)]
    p,t,n=solve38(X,S)
    witness={a:direct38(X,S,a)for a in itertools.permutations(range(q),k)}
    nvisited+=len(witness)
    m=max(witness.values())
    assert p==m and t==[u for u,w in witness.items() if w==m]
    if k<=5:
     o=order38(X); V,J=decomp38(X,S,o)
     for a,w in witness.items():
      path=V.copy()
      g=0
      for d,i in enumerate(o):
       assert int(path.max(axis=1).sum())+g>=w
       g+=int(path[0,a[i]]);path=path[1:,:]+J[d][a[i],:,:]
      assert g==w
    outcomes.append([q,k,p,len(t)])
 assert floor38(1,2)==-64 and floor38(2,1)==64 and floor38(1,1)==0
 for a,b in itertools.product(range(1,50),repeat=2):
  assert floor38(a,b)==math.floor(64*math.log2(a/b))
 assert mat38(['za','bz'],'ab')==[[0,1,0],[0,0,1],[0,0,0]]
 assert mat38(['b','aa'],'ab')==[[1,1,0],[1,0,1],[0,0,1]]
 assert mat38(['abzaab'],'ab')==[[1,0,0],[1,2,0],[0,0,1]]
 assert substr38('ckhiiineesh','P')[::-1]==('sh','ee','iiin','ckh')
 return [len(outcomes),nvisited,h5(stable(outcomes))]

def fp48(x):
 return h5(stable(x))
def rev48(X):
 k=len(X)-1
 return [[X[j+1 if j<k else 0][i-1 if i else k]for j in range(k+1)]for i in range(k+1)]
def positions48():
 sizes={};proof={};fit={};hold={}
 for code,E,T,Y,K,X,h,size in input48():
  f=Counter(u for w in E for u in w)
  J=sorted(f,key=lambda u:(-f[u],u))[:16]
  assert len(J)==len(set(J))==16
  N=mat38(E,J)
  S=latin38(N)
  assert rev48(X)==mat38([w[::-1]for w in T],K)
  assert X==mat38(([K.index(i)if i in K else -1 for i in w]for w in T),list(range(10)))
  sizes[code]=size
  proof[code]=fp48([fp48(r)for r in [E,T,Y,J,K,h,N,X,S]])
  fit[code]=(X,S)
  hold[code]=(K,J,h)
 assert fp48(sizes)=='bfec4ed7bbda43880cfff61d8e6a99a97ddc7a3389be695ca090ea965545314d' and len(proof)==108
 return [sizes,proof],fit,hold
def estimate48(X,S):
 out=[];keys=[]
 for Y in (X,rev48(X)):
  b,labels,_=solve38(Y,S)
  assert all(direct38(Y,S,lab)==b for lab in labels)
  out.append([b,len(labels),fp48(labels)])
  keys.append(labels)
 U=tuple(range(len(X)-1))
 out.append([direct38(X,S,U),1,fp48([U])])
 keys.append([U])
 return out,keys
def train48(fit):
 cache={}
 sums={};scores={};keys={}
 for name,(X,S) in fit.items():
  h=fp48([X,S])
  if h not in cache:cache[h]=estimate48(X,S)
  r,k=cache[h]
  sums[name]=fp48(r)
  scores[name]=[[y,z]for y,z,s in r];keys[name]=k
 return [sums,scores],keys
def gate48(n,L):
 c,_,w=L[0][:3]
 return n>=50 and c>=8 and 2*w>=n and all(c>r[1] and w>r[3]for r in L[1:])
def mark48(X,S,K,J,h,models):
 ref=[J.index(y)if y in J else -1 for y in K]
 a=sum(i>=0 for i in ref)
 mask=[{K.index(i)for i in w}for w in h]
 assert all(len(m)for m in mask)
 count=sum(all(ref[i]>=0 for i in w)for w in mask)
 score=[direct38(Z,S,ref) if a==len(K)else None for Z in (X,rev48(X))]
 L=[]
 for ts in models:
  pair=[]
  for m in ts:
   good={i for i,x in enumerate(m)if x==ref[i]}
   n=sum(w<=good for w in mask)
   table={x:J[j]for x,j in zip(K,m)}
   assert n==sum(all(table[i]==i for i in w)for w in h)
   assert n<=count
   pair.append([len(good),n])
  c,w=zip(*pair)
  L.append([min(c),max(c),min(w),max(w),fp48(pair)])
 return [a,*score,count,L,gate48(len(h),L)]
def truth48(fit,hold,models,scores):
 sig={};rows={};gates={}
 for code in sorted(fit):
  r=mark48(*fit[code],*hold[code],models[code])
  for i,y in enumerate(r[1:3]):
   if y is not None:assert y<=scores[code][i][0]
  sig[code]=fp48(r)
  rows[code]=r[:4]+[[z[:4] for z in r[4]],r[5]]
 for u in 'RGP':
  for a,b in itertools.permutations('123',2):
   gates[u+a+b]=all(rows[e+u+a+b+x][-1]for e in FNS for x in '01')
  gates[u]=all(gates[u+a+b]for a,b in itertools.permutations('123',2))
 return [sig,rows,gates]
def toy48():
 r=toy38()
 TS=[('sh','ee','ch'),('s','h','ee','ch'),('sh','y','s','sh','ee'),('h',),('ch','sh')]
 K=['ee','ch','sh'];J=['s','ee','h','sh','ch']
 assert len(TS[0])!=len(TS[1]) and ''.join(TS[0])==''.join(TS[1])
 X=mat38(TS,K)
 assert rev48(rev48(X))==X and rev48(X)==mat38([w[::-1]for w in TS],K)
 assert mat38([('sh','s','ch')],K)[3][1]==0
 S=latin38(mat38(TS,J))
 a,keys=estimate48(X,S)
 perm={y:chr(65+i)for i,y in enumerate(reversed(J))};perm['y']='Y'
 assert estimate48(mat38([[perm[y]for y in w]for w in TS],[perm[i]for i in K]),S)==(a,keys)
 direct=mark48(X,S,K,J,[TS[0]],keys)
 assert direct[0]==3 and direct[3]==1
 t=mark48(X,S,['z','ch','sh'],J,[('z','ch','sh')],keys)
 assert t[:4]==[2,None,None,0]
 empty=[[0]*4 for i in range(4)]
 assert [b[1]for b in estimate48(empty,S)[0]]==[60,60,1]
 test=[[8,9,25,26],[6,7,23,24],[5,7,18,24]]
 assert gate48(50,test) and not gate48(51,test)and not gate48(49,test)
 assert not gate48(50,[test[0],test[0],test[2]])
 return [r,fp48([X,S,a,direct,t])]

if __name__=='__main__':
 pre,fit,hold=positions48()
 assert fp48([pre,toy48()])=='4d72d69a6939bef998077eed406720b4496894fef33f34249346a49470d12c85'
 scores,hidden=train48(fit)
 assert fp48(scores)=='a27b9554939fdd151192fcb3c6a5526d0fa5c69120a6a33858ee7b14547fdb17'
 verify,keys=train48(fit)
 assert scores==verify and hidden==keys
 check=truth48(fit,hold,keys,scores[1])
 assert fp48(check)=='168f5261712d84408eb0fded4995b9b0ebbecedb9f7fcf2a977877ef956fb701'
 print(stable(pre[0])+stable(scores)+stable(check),end='')

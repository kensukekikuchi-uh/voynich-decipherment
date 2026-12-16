"""C55-W: Learn gap locations from counts, not reference break positions."""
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

def fp(x):return h5(stable(x))

def sections50(edi):
 rows=[]
 for line in (R/FNS[edi]).read_text().splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)[.]([^.,]+),.P0>(.*)',line)
  if not m:continue
  f,n,y=m.groups()
  code=H[f]['H'];b=int(H[f]['B'])
  if code not in '123':continue
  for piece in re.split(r'<[-~]>',y):
   seq=[]
   for w in re.split(r'[.\s]+',re.sub(r'<[^>]*>','',piece).strip('. \t'))+['']:
    if re.fullmatch('[a-z]+',w):
     seq.append(w)
    elif seq:
     rows.append((code,b,seq));seq=[]
 return rows
def base50(edi):
 rows=sections50(edi);ans={}
 for h in '123':
  for x in (0,1):
   ans[h+str(x)]=[[b,''.join(words)]for label,b,words in rows if h==label and b%2==x]
 return ans
def counts50(rs):
 return [len(rs),len(set(r[0]for r in rs)),sum(len(r[1])for r in rs),len(set(''.join(r[1]for r in rs))),fp(rs)]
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

def collect50():
 bags={};dims={}
 for ed in FNS:
  tmp=sections50(ed)
  bins={h+str(x):[(b,seq)for label,b,seq in tmp if h==label and b%2==x]for h in '123'for x in (0,1)}
  bags[ed]=bins
  dims[ed]={k:counts50(plain50(L))for k,L in bins.items()}
 assert fp(dims)=='04018f829d9c9f11a3c19b8ec129f3ad426474ee1b605644062f03430a5ebd56'
 return bags,dims
def plain50(L):return [[b,''.join(ws)]for b,ws in L]
def anon50(L):
 seq=[s for b,s in plain50(L)]
 assert seq==[''.join([s])for s in seq]==[''.join(list(s))for s in seq]
 return seq
def rank50(seq,m):
 t=Counter(''.join(seq))
 order=sorted(t,key=lambda q:-t[q])[:m]
 assert len(order)==m
 return order
def map50(seq,S):
 key={s:i for i,s in enumerate(S)}
 return [[key.get(ch,len(S))for ch in r]for r in seq]
def raw50(arr,k):
 M=[[0]*k for i in range(k)]
 for row in arr:
  for a,b in zip(row,row[1:]):
   if a<k and b<k:M[a][b]+=1
 return M
def labels50(ws):
 y=[]
 for _,r in ws:
  h=[]
  for w in r:
   assert w
   h.extend([0]*(len(w)-1)+[1])
  assert h and sum(h[:-1])==len(r)-1
  y.append(h[:-1])
 return y
def inputs50(t,y):
 K=rank50(t,10)
 A=map50(t,K);B=map50(y,K)
 return K,raw50(A,10),A,B
def pad50(U):
 return [[0]*(len(U)+1)]+[list(row)+[0]for row in U]
def rev50(A):return [list(x)for x in zip(*A)]
def fit50(X,S):
 records=[];keys=[]
 P=pad50(S)
 for w in [X,rev50(X)]:
  W=pad50(w)
  top,ties,count=solve38(W,P)
  assert all(top==sum(w[i][j]*S[c][d]for i,c in enumerate(u)for j,d in enumerate(u))for u in ties)
  records.append([top,len(ties),fp(ties)])
  keys.append(ties[0])
 U=tuple(range(len(X)))
 records.append([direct38(pad50(X),P,U),1,fp([U])])
 return records,keys+[U]
def confusion50(P,Z):
 tp=fpn=fn=tn=sse=matches=0
 assert len(P)==len(Z)
 for q,r in zip(P,Z):
  assert len(q)==len(r)
  ok=True
  for v,z in zip(q,r):
   one=v>32768
   if one:
    if z:tp+=1
    else:fpn+=1
   else:
    if z:fn+=1
    else:tn+=1
   sse+=(v-(z<<16))**2
   if one!=z:ok=False
  matches+=ok
 assert tp+fpn+fn+tn==sum(map(len,Z))
 return [tp,fpn,fn,tn,sse,matches]
def count55(E):
 # Pass only the number of words and the concatenation, never a break position.
 return [(''.join(w),len(w)-1)for b,w in E]

def mask55(E,side):
 alt=[]
 for b,W in E:
  w=''.join(W);g=len(W)-1
  assert 0<=g<len(w)
  artificial=(list(w[:g])+[w[g:]] if side==0 else [w[:len(w)-g]]+list(w[len(w)-g:]))
  alt.append((b,artificial))
 return alt

def eligible55(A):
 by=defaultdict(list)
 for i,(seq,c) in enumerate(A):
  if 0<c<len(seq)-1:by[len(seq)].append(i)
 out=[]
 for idx in by.values():
  if len({A[i][1]for i in idx})<2:continue
  for i,j in zip(idx,idx[1:]+idx[:1]):
   out.append([i,*A[i],A[j][1]])
 out.sort(key=lambda t:t[0])
 assert Counter((len(q),c)for _,q,c,r in out)==Counter((len(q),r)for _,q,c,r in out)
 return out

def prepare55():
 b,_=collect50()
 R={};study={};seals={};secret={}
 for ed,bins in b.items():
  for a in '123':
   for x in '01':
    E=bins[a+x]
    src=count55(E)
    assert src==count55(mask55(E,0))==count55(mask55(E,1))
    seq=[t for t,c in src]
    J=rank50(seq,16)
    raw=map50(seq,J)
    N=raw50(raw,16);S=latin38(N)
    A=[[q,c]for q,(_,c)in zip(raw,src)]
    W=eligible55(A)
    for d in '123':
     if d==a:continue
     T,Y=bins[d+x],bins[d+str(1-int(x))]
     p=inputs50(anon50(T),anon50(Y))
     for m in ([1],list):
      def masked(sets):
       return anon50([(b,[q]if type(m)==list else list(q))for b,q in plain50(sets)])
      assert p==inputs50(masked(T),masked(Y))
     K,X,Q,y=p
     e=ed+a+d+x
     sig=list(map(fp,[J,K,N,X,S,Q,y]))
     seals[e]=sig
     R[e]=[sig,fp(A),fp(W),len(A),len(W),len(set(len(v[1])for v in W)),sum(len(m[1])-1 for m in W),sum(c for i,q,c,r in W),sum(c!=r for i,q,c,r in W)]
     study[e]=(W,X,S,y);secret[e]=Y
 assert len(R)==36 and fp(seals)=='0b8bdab3b7698dc34374d917132e3c132525b48ef361adccc3754e7f4db20a9c'
 return R,study,secret

def exact55(M,R):
 from fractions import Fraction
 n=len(M);t=[row+[v]for row,v in zip(M,R)]
 prev=1
 for k in range(n-1):
  piv=t[k][k]
  assert piv>0
  for i in range(k+1,n):
   a=t[i][k]
   for j in range(k+1,n+1):
    t[i][j],res=divmod(t[i][j]*piv-a*t[k][j],prev)
    assert not res
  prev=piv
 x=[0]*n
 for i in reversed(range(n)):
  x[i]=Fraction(t[i][-1]-sum(t[i][j]*x[j]for j in range(i+1,n)),t[i][i])
 assert all(sum(z*q for z,q in zip(row,x))==v for row,v in zip(M,R))
 return x

def clip55(z):return min(65536,max(0,z))
def cert55(M,R,start=None):
 # M = A' A + 8I. For any integer vector p,
 # ||M^-1(Mp - d R)||_inf <= ||Mp - d R||_1 / 8.
 # Round only where the whole interval has the same clipped floor.
 d=1<<43
 if start is None:
  start=[int(round(v*d))for v in np.linalg.solve(np.asarray(M,dtype=float),np.asarray(R,dtype=float))]
 L=sum(abs(sum(u*v for u,v in zip(row,start))-h*d)for row,h in zip(M,R))
 out=[None]*len(M)
 for i,q in enumerate(start):
  if M[i][i]==8:
   assert not R[i] and sum(map(abs,M[i]))==8
   out[i]=0;continue
  def bound(v):return clip55((v*65536)//(d*8))
  a=bound(8*q-L);b=bound(8*q+L)
  if a==b:out[i]=a
 if any(k is None for k in out):
  active=[i for i in range(len(M))if M[i][i]>8]
  m=[[M[i][j]for j in active]for i in active]
  x=exact55(m,[R[i]for i in active])
  for i,q in zip(active,x):
   v=clip55(int((65536*q)//1))
   assert out[i]in (None,v)
   out[i]=v
 assert min(out)>=0 and max(out)<=65536
 return out

def design55(W,k):
 tran={v:i for i,v in enumerate(k)}
 m=len(k)+1
 out=[]
 for _,q,_,_ in W:
  t=[tran.get(j,m-1)for j in q];v=[0]*(m*m)
  for i,j in zip(t,t[1:]):v[i*m+j]+=1
  assert sum(v)==len(q)-1
  out.append(v)
 return out
def lin55(A,counts):
 n=len(A[0])
 # Accumulate only integers. Cross-products are bounded by this whole-stream limit.
 assert len(A)==len(counts) and 8+sum(sum(row)**2 for row in A)<2**62
 assert all(min(row)>=0 and 0<=c<=sum(row)for row,c in zip(A,counts))
 X=np.asarray(A,dtype=np.int64);t=np.asarray(counts,dtype=np.int64)
 M=(X.T@X+8*np.eye(n,dtype=np.int64)).tolist()
 R=(X.T@t).tolist()
 return cert55(M,R),fp([M,R])

def call55(p,y,m=11):
 return [[p[m*i+j]for i,j in zip(s,s[1:])]for s in y]

def predict55(study):
 out={};scores={}
 for e,(W,X,S,y)in study.items():
  fit,ks=fit50(X,S)
  matrices=[];coeff=[]
  c=[item[2]for item in W];r=[item[3]for item in W]
  for k,num in zip(ks+[ks[0]],[c,c,c,r]):
   A=design55(W,k)
   pv,z=lin55(A,num)
   matrices.append(z);coeff.append(pv)
  coeff.append([65536*sum(c)//sum(len(q)-1 for i,q,a,d in W)]*121)
  pred=[call55(h,y)for h in coeff]
  out[e]=[fit,matrices,list(map(fp,coeff)),list(map(fp,pred))]
  scores[e]=pred
 return out,scores

def compare55(v,z):
 def spans(cuts):
  g=[i for i,x in enumerate(cuts,1)if x]
  return set(zip(g,g[1:]))
 extras=[0,0,0]
 for y,r in zip(v,z):
  p=spans([j>32768 for j in y]);t=spans(r)
  for i,x in enumerate([t,p,t&p]):extras[i]+=len(x)
 return confusion50(v,z)+extras

def gates55(rows):
 a=rows[0];t,f,n=a[:3];m=f+n
 one=t>0 and 4*t>=3*m and all(a[4]<b[4]and m<sum(b[1:3])for b in rows[1:])
 two=one and min(a[6:8])>0 and 2*a[-1]>=max(a[6:8])and all(a[-1]>b[-1]for b in rows[1:])
 three=one and 2*t>=3*m
 return list(map(int,(one,two,three)))
def held55(P,secret):
 out={}
 for e,W in secret.items():
  Z=labels50(W)
  v=[compare55(b,Z)for b in P[e]]
  out[e]=[fp(Z),v,gates55(v)]
 return out
def toy55():
 import random
 from fractions import Fraction
 rnd=random.Random(9381)
 audit=[]
 for p in range(1,9):
  for _ in range(16):
   A=[[rnd.randint(0,7)for i in range(p)]+[0]for j in range(rnd.randint(1,9))]
   y=[rnd.randint(0,sum(t))for t in A]
   M=[[sum(v[i]*v[j]for v in A)+8*(i==j)for i in range(p+1)]for j in range(p+1)]
   R=[sum(t[j]*s for t,s in zip(A,y))for j in range(p+1)]
   # Exact normal equations checked using original design residuals.
   q=exact55(M,R)
   for j,x in enumerate(q):
    assert 8*x==sum(t[j]*(s-sum(v*u for v,u in zip(t,q)))for t,s in zip(A,y))
   expected=[clip55(math.floor(z*65536))for z in q]
   assert lin55(A,y)==(expected,fp([M,R]))
   assert cert55(M,R,[0]*len(M))==expected
   audit.append(expected)
 # Zero, negative, one, half, above one and exact clipping.
 A=[[20,0,0],[20,20,0]]
 q=exact55([[808,400,0],[400,408,0],[0,0,8]],[800,800,0])
 assert q[1]>1
 assert lin55(A,[0,40])[0][1:]==[65536,0]
 assert lin55(A,[20,0])[0][1]==0
 assert exact55([[9]],[8])[0]==Fraction(8,9)
 assert lin55([[4],[4]],[4,1])[0]==[32768]
 assert lin55([[8],[8]],[8,8])[0]==[65536*128//136]
 seq=[([0]*l,c)for l,c in [(1,0),(3,1),(4,1),(4,3),(4,1),(4,2),(8,2),(8,2),(5,2),(5,1)]]
 w=eligible55(seq)
 assert [(i,c,r)for i,x,c,r in w]==[(2,1,1),(4,1,2),(5,2,1),(8,2,1),(9,1,2)]
 assert design55([(0,[1,2,3,3],1,1)],(2,1))==[[0,0,1,1,0,0,0,0,1]]
 E=[(0,['a','bcd','ef']), (2,['ab','c','d']),(4,['e','b','d'])]
 assert count55(E)==count55(mask55(E,0))==count55(mask55(E,1))
 assert labels50(E)!=labels50(mask55(E,0)) and labels50(E)!=labels50(mask55(E,1))
 assert compare55([[32768,32769,32769,0],[]],[[1,1,1,0],[]])[-3:]==[2,1,1]
 a=[3,2,0,30,100,0,3,4,2];b=[2,1,2,0,101,0,3,3,1]
 assert gates55([a,b,b,b,b])==[1,1,1]
 a[0]=2;assert gates55([a,b,b,b,b])==[1,1,0]
 b[4]=100;assert gates55([a,b,b,b,b])==[0,0,0]
 return [len(audit),fp(audit),fp(w)]

if __name__=='__main__':
 rows,study,secret=prepare55()
 pre=[rows,toy55()]
 assert fp(pre)=='77acf59b15469419293038cb792fb0217b8226943de529610324863ff7084520'
 fit,forecasts=predict55(study)
 assert fp(fit)=='6291a2b7a2a6fce4651c07f0950462cd0ee734dd3af0eebc51310cb38387c7d3'
 replay,pred=predict55(study)
 assert replay==fit and pred==forecasts
 result=held55(pred,secret)
 assert fp(result)=='4012a84663ace497e56947e828890f2f27a54443edb3bcbd3edf16a54a8f71c8'
 sub=''.join(stable({k:v for k,v in fit.items()if k.startswith(ed)})for ed in ('ZL','IT','RF'))
 print(stable(pre)+sub+stable(result),end='')

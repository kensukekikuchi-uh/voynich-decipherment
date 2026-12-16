"""C52-X: recover word spans when the units and boundaries are anonymous."""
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
def hist50(E,m):
 C=[[[0,0]for j in range(m+1)]for i in range(m+1)]
 J=rank50(anon50(E),m)
 A=map50(anon50(E),J)
 N=raw50(A,m)
 for r,Z in zip(A,labels50(E)):
  assert len(Z)+1==len(r)
  for a,b,z in zip(r,r[1:],Z):C[a][b][z]+=1
 assert [[sum(t)for t in line[:m]]for line in C[:m]]==N
 return J,N,latin38(N),C
def inputs50(t,y):
 K=rank50(t,10)
 A=map50(t,K);B=map50(y,K)
 return K,raw50(A,10),A,B
def prep50():
 raw,dims=collect50()
 p={};estim={};private={}
 for ed,bins in raw.items():
  ref={k:hist50(r,16)for k,r in bins.items()}
  for b in '123':
   for x in (0,1):
    T,Y=bins[b+str(x)],bins[b+str(1-x)]
    t,y=anon50(T),anon50(Y)
    K,X,ranked,vis=inputs50(t,y)
    for mask in (lambda s:[s],list):
     f=lambda L:anon50([(v,mask(''.join(w)))for v,w in L])
     assert inputs50(f(T),f(Y))==(K,X,ranked,vis)
    for a in '123':
     if a==b:continue
     e=ed+a+b+str(x)
     J,N,S,C=ref[a+str(x)]
     p[e]=[fp(z)for z in [J,K,N,X,S,C,ranked,vis]]
     estim[e]=(X,S,C,vis)
     private[e]=(K,J,Y)
 assert len(p)==36
 return [dims,p],estim,private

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
def pool50(C,key):
 out=len(key);inv={c:i for i,c in enumerate(key)}
 assert len(inv)==out and max(inv)<len(C)-1
 D=[[[0,0]for _ in range(out+1)]for _ in range(out+1)]
 for a,r in enumerate(C):
  i=inv.get(a,out)
  for b,v in enumerate(r):
   j=inv.get(b,out)
   for z in range(2):D[i][j][z]+=v[z]
 for z in range(2):assert sum(cell[z]for r in D for cell in r)==sum(cell[z]for r in C for cell in r)
 return D
def quant50(a,b):
 assert 0<a<b
 return (a<<16)//b
def p50(df):return quant50(df[1]+1,sum(df)+2)
def make50(C,keys):
 pooled=[pool50(C,k)for k in keys]
 tables=[[[p50(v)for v in row]for row in M]for M in pooled]
 F=pooled[0]
 def totals(seq):return [sum(c)for c in zip(*seq)]
 left=list(map(totals,F));right=list(map(totals,zip(*F)))
 size=totals(left)
 assert totals(right)==size
 def both(a,b):
  g=(a[1]+1)*(b[1]+1)*(size[0]+1)
  d=(a[0]+1)*(b[0]+1)*(size[1]+1)
  return quant50(g,g+d)
 for f in (lambda a,b:p50(a),lambda a,b:p50(b),lambda a,b:p50(size),both):
  tables.append([[f(a,b)for b in right]for a in left])
 return tables
def infer50(model,Y):
 return [[model[i][j]for i,j in zip(r,r[1:])]for r in Y]
def predict50(D):
 signs={};bags={}
 for e,(X,S,C,y)in sorted(D.items()):
  est,keys=fit50(X,S)
  ms=make50(C,keys)
  preds=[infer50(M,y)for M in ms]
  assert len(preds)==7 and all(len(y)==len(t)for t in preds)
  signs[e]=[est,[[fp(M),fp(v)]for M,v in zip(ms,preds)]]
  bags[e]=keys,preds
 return signs,bags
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
def flag50(n,rows):
 t,f,g,_,sse,_=rows[0]
 win=[f+g<v[1]+v[2] and sse<v[4]for v in rows[1:]]
 base=n>=8 and 2*t+f+g>0 and 2*t>=3*(f+g) and all(win[:-1])
 return [int(base),int(base and win[-1])]
def evaluate50(private,records):
 rows={}
 for e,(K,J,Y)in sorted(private.items()):
  Z=labels50(Y)
  keys,preds=records[e]
  nhit=[sum(K[i]==J[t]for i,t in enumerate(k))for k in keys]
  stats=[confusion50(g,Z)for g in preds]
  rows[e]=[nhit,fp(Z),stats,*flag50(nhit[0],stats)]
 dirs={}
 for a,b in itertools.permutations('123',2):
  dirs[a+b]=[int(all(rows[ed+a+b+x][m]for ed in FNS for x in '01'))for m in (3,4)]
 return [rows,dirs]

def toy50():
 import random
 rng=random.Random(50123)
 A=[]
 for n in range(2,8):
  for k in range(1,n+1):
   for z in (1,2,3,11):
    X=[[rng.randrange(z)for _ in range(k)]for _ in range(k)]
    S=latin38([[rng.randrange(z)for _ in range(n)]for _ in range(n)])
    est,chosen=fit50(X,S)
    for ix,W in enumerate([X,rev50(X)]):
     allp={p:sum(W[i][j]*S[v][w]for i,v in enumerate(p)for j,w in enumerate(p))for p in itertools.permutations(range(n),k)}
     m=max(allp.values())
     ties=[p for p,y in allp.items()if y==m]
     assert est[ix]==[m,len(ties),fp(ties)]and chosen[ix]==ties[0]
     A.append([n,k,z,m,len(ties)])
    assert chosen[2]==tuple(range(k))
 assert rank50(['babacabc'],3)==['b','a','c']
 assert map50(['abacz'],['a','b'])==[[0,1,0,2,2]]
 assert raw50([[0,2,1],[1],[0,1]],2)==[[0,1],[0,0]]
 sample=[(1,['bc','d','eaa']),(2,['a']),(1,['aa','ac'])]
 assert labels50(sample)==[[0,1,1,0,0],[],[0,1,0]]
 assert anon50(sample)==['bcdeaa','a','aaac']
 J,N,S,C=hist50(sample,4)
 assert J==list('acbd')
 keys=[(0,2),(1,3),(0,1)]
 for key in keys:
  K=[J[i]for i in key];M=map50(anon50(sample),K)
  oracle=[[[0,0]for _ in range(3)]for _ in range(3)]
  for row,z in zip(M,labels50(sample)):
   for j,v in enumerate(z):oracle[row[j]][row[j+1]][v]+=1
  assert oracle==pool50(C,key)
 ms=make50(C,keys)
 assert len(ms)==7 and all(len(t)==3 for t in ms)
 assert all(0<z<65536 for t in ms for r in t for z in r)
 assert quant50(1,2)==32768 and quant50(1,3)==21845
 y=confusion50([[32768,32769],[],[65535,1]],[[0,1],[],[0,1]])
 assert y==[1,1,1,1,32768**2+32767**2+2*65535**2,2]
 A1=[3,1,1,10,100,0];B1=[2,3,2,8,110,0]
 assert flag50(8,[A1]+[B1]*6)==[1,1]and flag50(7,[A1]+[B1]*6)==[0,0]
 assert flag50(8,[A1]+[B1]*5+[A1])==[1,0]
 assert flag50(8,[[2,1,2,10,99,1]]+[B1]*6)==[0,0]
 return [len(A),fp(A),fp([J,N,S,C,ms,y])]


def prep52():
 p,t,o=prep50()
 assert fp([p,toy50()])=='2aa55eff05096a5eda3ebb2c82056cb6bf172e6add563dd4a1832aeb1a586cf5'
 bins,_=collect50()
 pre,models,private={},{},{}
 for e,(X,S,C,vis)in t.items():
  ed=e[:2];a,b,x=e[-3:]
  E=bins[ed][a+x];T=bins[ed][b+x]
  K,J,Y=o[e]
  A=map50(anon50(E),J)
  Z=labels50(E)
  pre[e]=[fp(A),fp(Z)]
  models[e]=(A,Z)
  private[e]=(E,T)
 return pre,t,o,models,private

def table52(A,truth,key):
 trans={c:i for i,c in enumerate(key)}
 size=len(key)
 tables=[defaultdict(lambda:[0,0])for i in range(3)]
 for row,z in zip(A,truth):
  r=tuple(trans.get(c,size)for c in row)
  n=len(r)
  assert len(z)==n-1
  for w,tab in enumerate(tables,1):
   for g in range(w,n-w+1):
    u=r[g-w:g+w]
    assert len(u)==2*w
    tab[u][z[g-1]]+=1
 out=[[[k,d,b]for k,(d,b)in sorted(t.items())]for t in tables]
 return tables,fp(out)
def predrow52(r,tables):
 n=len(r);r=tuple(r)
 out=[]
 for g in range(1,n):
  d,b=tables[0].get(r[g-1:g+1],(0,0))
  v=p50([d,b])
  q=[v]
  for w in (2,3):
   if w<=min(g,n-g):
    d,b=tables[w-1].get(r[g-w:g+w],(0,0))
    v=(65536*b+8*v)//(d+b+8)
   q.append(v)
  out.append(q)
 return [[v[j] for v in out]for j in range(3)]
def predict52(t,models):
 sig,records=predict50(t)
 assert fp(sig)=='28617714587130eb7a09f0a2774396003c3cee92f82afb474d9436cb92d40056'
 signs,bags={},{}
 for e,(X,S,C,y)in t.items():
  keys,base=records[e]
  A,Z=models[e]
  sigs=[];preds=[]
  for j,key in enumerate(keys):
   tables,h=table52(A,Z,key)
   sigs.append(h)
   q1,q2,q3=zip(*(predrow52(r,tables)for r in y))
   assert list(q1)==base[j]
   if j==0:second=q2
   preds.append(q3)
  preds.extend([second,base[0]])
  signs[e]=[sigs,list(map(fp,preds))]
  bags[e]=preds
 return signs,bags,records

def spans52(cuts):
 positions=[j for j,z in enumerate(cuts,1)if z]
 return set(zip(positions,positions[1:]))
def report52(pred,Z,text,seen,K,good):
 bybin=[[0,0,0,0,set()]for j in range(3)]
 assert len(pred)==len(Z)==len(text)
 assert good<=K
 for scores,true,y in zip(pred,Z,text):
  assert len(scores)==len(true)==len(y)-1
  p=spans52([i>32768 for i in scores])
  g=spans52(true)
  for i,j in p|g:
   sub=y[i:j]
   assert 0<i<j<len(y)
   novel=sub not in seen
   cover=novel and all(c in K for c in sub)
   ok=(i,j)in p and (i,j)in g
   exact=ok and all(c in good for c in sub)
   for state,use in zip(bybin,[True,novel,cover]):
    if not use:continue
    state[0]+=(i,j)in g
    state[1]+=(i,j)in p
    state[2]+=ok
    state[3]+=exact
    if exact:state[4].add(sub)
 assert bybin[1][3:]==bybin[2][3:]
 return [confusion50(pred,Z)]+[[a,b,c,d,len(e)]for a,b,c,d,e in bybin]
def checks52(stats):
 rows=[stats[j]for j in (1,2,4)]
 A,B,C,D=stats[0]
 t,f,n,_,v,_=A
 base=(t>0 and 2*t>=3*(f+n)and all(v<r[0][4]and f+n<sum(r[0][1:3])for r in rows))
 novel=(base and min(C[:2])>=50 and 2*C[2]>=max(C[:2])and all(C[2]>r[2][2]for r in rows))
 full=novel and min(D[:2])>=30 and 2*D[3]>=max(D[:2])and D[4]>=10
 return list(map(int,[base,novel,full]))
def evaluate52(o,private,bags,records):
 old=evaluate50(o,records)
 assert fp(old)=='11baa51de34a80530b103d9e61934928ced160deff85cead316ee8f2f5d9840b'
 ans={}
 for e,(K,J,Y)in o.items():
  Z=labels50(Y)
  assert fp(Z)==old[0][e][1]
  E,T=private[e]
  seen={w for _,r in E+T for w in r}
  keys=records[e][0]
  names=[{K[i]for i,c in enumerate(k)if K[i]==J[c]}for k in keys]
  text=anon50(Y)
  by=[report52(bags[e][i],Z,text,seen,set(K),names[j]) for i,j in enumerate([0,1,2,0,0])]
  assert by[4][0]==old[0][e][2][0]
  assert all(r[h][0]==by[0][h][0]for r in by for h in (1,2,3))
  ans[e]=[fp(Z),by,checks52(by)]
 return ans

def toy52():
 import random
 gen=random.Random(265001)
 rec=[]
 for n in range(1,8):
  for v in product([0,1],repeat=n-1):
   expected={(a,b)for a in range(1,n)for b in range(a+1,n) if v[a-1]and v[b-1] and not any(v[a:b-1])}
   assert spans52(v)==expected
   rec.append(sorted(expected))
 roles=[
  ('a','aa','b','c','ab','c','d'),('aba','c','b','a'),('aa','a','c','d'),('a','b','a'),('c',)
 ]
 run=list(enumerate(roles))
 K=list('abc');J=list('bcad')
 A=map50(anon50(run),J);Y=map50(anon50(run),K)
 Z=labels50(run)
 tab,sig=table52(A,Z,(2,0,1))
 assert predrow52([0],tab)==[[],[],[]]
 assert predrow52([3,3],tab)==[[32768]]*3
 for n in range(1,10):
  for _ in range(20):
   v=gen.choices(range(4),k=n);p=predrow52(v,tab)
   for g in range(1,n):
    ans=0
    for w in (1,2,3):
     vals=[]
     for a,z in zip(Y,Z):
      for h,cut in enumerate(z,1):
       if w<=min(g,h,n-g,len(a)-h)and all(v[g+j]==a[h+j]for j in range(-w,w)):vals.append(cut)
     ans=(65536*(1+sum(vals)))//(len(vals)+2) if w==1 else (65536*sum(vals)+8*ans)//(len(vals)+8)
     assert p[w-1][g-1]==ans
 raw=['zzabca','aabca','z','vvaavv']
 truth=[[0,1,1,1,1],[1,1,1,1],[],[0,1,0,1,0]]
 exact=[[32768+i for i in t]for t in truth]
 assert report52(exact,truth,raw,{'aa'},set('ab'),set('a'))[1:]==[[7,7,7,3,2],[6,6,6,2,1],[4,4,4,2,1]]
 exact[0][2]=32768
 assert report52(exact,truth,raw,{'aa'},set('ab'),set('a'))[1:]==[[7,6,5,2,2],[6,5,4,1,1],[4,3,2,1,1]]
 a=[[300,120,80,500,999,1],[100,90,50,15,10],[80,70,40,15,10],[30,30,20,15,10]]
 b=[[300,121,80,500,1000,1],[],[80,70,39],[]]
 assert checks52([a,b,b,a,b])==[1,1,1]
 a[3][-1]=9;assert checks52([a,b,b,a,b])==[1,1,0]
 b[2][2]=40;assert checks52([a,b,b,a,b])==[1,0,0]
 b[0][4]=999;assert not any(checks52([a,b,b,a,b]))
 return [fp(rec),sig,180]

if __name__=='__main__':
 pre,t,o,models,private=prep52()
 setup=[pre,toy52()]
 assert fp(setup)=='841d45b3ba43d66e530b6000b61991cb37947ffb7b7870c414b55497e0101cce'
 scores,results,bases=predict52(t,models)
 assert fp(scores)=='03ce4dd0200e7c92826a59c89452ad665d9bbfb899fb93c7d9da0149a9e213f2'
 check,again,newbase=predict52(t,models)
 assert check==scores and results==again and bases==newbase
 final=evaluate52(o,private,again,newbase)
 assert fp(final)=='8ac7b0661159661720dba997c6c890b2e13f17c47faf37bcd1dd5beaad188235'
 print(stable(setup)+stable(scores)+stable(final),end='')

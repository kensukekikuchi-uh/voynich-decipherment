"""C78-L2, single-branch all-key lower bound. Python + NumPy. Local fixed sources only."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache,cache
from fractions import Fraction
from itertools import chain,product
import json,hashlib,sys,numpy as np,re,math,unicodedata,itertools
if not __debug__:raise RuntimeError('Run with assertions enabled')
alphabet='abcdefghijklmnopqrstuvwxyz'
def h5(x):
    return hashlib.sha256(x.encode('ascii') if isinstance(x, str) else x).hexdigest()

def stable(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n'
def letters(w):
    return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|[a-z]', w))
def substr38(w,d):
 if d=='R':return tuple(w)
 if d=='G':return letters(w)
 if d=='P':return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|iiin|iin|in|eee|ee|[a-z]',w))
 raise ValueError

def fp(x):return h5(stable(x))

import random
alphabet='abcdefghijklmnopqrstuvwxyz'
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

import re,html,unicodedata
import xml.etree.ElementTree as ET
import hashlib,sys,json
def sha(z):return hashlib.sha256(z if isinstance(z,bytes)else z.encode('utf-8')).hexdigest()

pt='https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm'
gt='https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data'
def tokenize(s):
 return re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',s))
def extractG(x):
 assert len(x)==1394523 and sha(x)=='3c458056e9975deb5ecab99dbae3a3718908a9399463213e25aacef128b9f999'
 ns='{http://www.tei-c.org/ns/1.0}'
 bookids='tg7 tg42 tg74 tg100 tg127 tg152'.split()
 parsed=ET.fromstring(x)
 selected=[]
 for el in parsed.iter(ns+'div'):
  if el.get('{http://www.w3.org/XML/1998/namespace}id') in bookids:
   selected.append([tokenize(''.join(p.itertext())) for p in el.iter(ns+'p') if ''.join(p.itertext()).strip()])
 assert [len(r)for r in selected]==[153,128,85,91,123,171]
 assert [sum(map(len,r)) for r in selected]==[27012,34978,30855,28725,30758,38280]
 return selected,[sha('\n\n'.join('\n'.join(map(' '.join,r))for r in selected[:i])+'\n')for i in (1,5,6)]
def ger(w):
 s=unicodedata.normalize('NFKD',w.lower().replace('ß','ss').replace('ſ','s'))
 s=''.join(c for c in s if not unicodedata.combining(c))
 return s if re.fullmatch('[a-z]+',s) else None
def counts(words,K):
 k=len(K); ix={x:i for i,x in enumerate(K)}; X=[[0]*(k+1)for _ in range(k+1)]
 for word in words:
  last=0
  for token in word:
   if token in ix:
    if last is not None:X[last][ix[token]]+=1
    last=ix[token]+1
   else:last=None
  if last is not None:X[last][k]+=1
 return X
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
def positions(T,Y,k=48):
 c=Counter(chain.from_iterable(T))
 K=[x for x,f in c.most_common(k)];ix=dict(zip(K,range(len(K))))
 n=[c[x]for x in K];X=counts(T,K)
 Z=[v for v in Y if all(x in ix for x in v)]
 old=set(T)
 U=[v for v in Z if len(v)>=2 and v not in old]
 W=list(dict.fromkeys(U))
 m=[len(T),len(Y),len(K),*map(fp,[n,X,T,Y,K])]
 for row in (Z,U,W):m.append([len(row),sum(len(w)+1 for w in row),fp(row)])
 # All rows retained as anonymous ranks only.
 enc=lambda v:bytes(ix.get(x,len(K))for x in v)
 return (K,n,X,[enc(v)for v in T],[[enc(v) for v in row]for row in (Z,U,W)]),m

def bits(a,b):
 assert 0<a<=b
 e=b.bit_length()-a.bit_length()
 if a<<e>b:e-=1
 a <<= e
 if b==a:return e<<16
 assert a<b<2*a
 w=80
 while True:
  lo,rem=divmod(b<<w,a); hi=lo+int(rem!=0)
  start=e
  for j in range(16):
   L,H=lo*lo,hi*hi; mark=2<<(w*2)
   if L>=mark:flag=1
   elif H<mark:flag=0
   else:break
   start=2*start+flag
   lo=L>>(w+flag)
   hi=-((-H)>>(w+flag))
  else:return start+1
  w*=2

# Encode words as bytes(0 .. size-1); size is EOS. BOS is one beyond EOS.
# Compute the loss pair lazily for each queried context.
def predict(words,size):
 end=size; bos=bytes([size+1])*3
 cnt=defaultdict(Counter)
 for word,m in Counter(words).items():
  v=bos+word+bytes([end])
  for i in range(3,len(v)):
   z=v[i]
   for d in range(4):cnt[v[i-d:i]][z]+=m
 total={k:sum(c.values()) for k,c in cnt.items()}
 @lru_cache(maxsize=300000)
 def cost(ctx,x):
  a=cnt[b''][x]+1; b=total[b'']+size+1
  p1=None
  for d in (1,2,3):
   key=ctx[-d:]
   if key in total:
    a,b=cnt[key][x]*b+8*a, (total[key]+8)*b
   if d==1:p1=bits(a,b)
  return p1,bits(a,b)
 def poly(seq):
  v=bos+seq+bytes([end])
  l1=l3=0
  for i in range(3,len(v)):
   a,b=cost(v[i-3:i],v[i])
   l1+=a;l3+=b
  return l1,l3
 return poly


def external78(words,L):
 table=defaultdict(Counter)
 for word,reps in Counter(words).items():
  u=(L+1,)*3+tuple(word)+(L,)
  for t in range(3,len(u)):
   for d in range(4):table[u[t-d:t]][u[t]]+=reps
 @cache
 def row(ctx):
  c=table.get(ctx,{})
  if not ctx:return tuple([sum(c.values())+L+1]+[1+c.get(j,0)for j in range(L+1)])
  prev=row(ctx[1:]);b=prev[0]
  return tuple([b*(sum(c.values())+8)]+[b*c.get(j,0)+8*prev[j+1]for j in range(L+1)])
 rows=[row((L+1,)*(3-j)+h)for j in range(4)for h in product(range(L),repeat=j)]
 assert all(Q==sum(q)and min(q)>0 for Q,*q in rows)
 row.cache_clear()
 return rows

def groups78(target,k,L):
 w=[0]*k;hist=defaultdict(lambda:[0]*(k+1))
 for word in target:
  v=(k+1,)*3+tuple(word)+(k,)
  for i in range(3,len(v)):
   hist[v[i-3:i]][v[i]]+=1
   if v[i]<k:w[v[i]]+=1
 groups=[]
 for u,c in sorted(hist.items()):
  V=tuple(sorted(set(z for z in u if z!=k+1)))
  groups.append((u,c,V))
 return groups,w

def intake78():
 global R,FNS
 R=Path(sys.argv[1]).parent; FNS={'ZL':Path(sys.argv[1]).name}
 assert h5(Path(sys.argv[1]).read_bytes())=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
 H={}
 for ln in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines():
  a=re.match(r'^<(f\d+[rv]\d*)>\s+<!',ln)
  if a:H[a[1]]=dict(re.findall(r'\$(\w)=([\w?@]+)',ln))
 u=[(int(H[p.split('.')[0]]['B'])%2,w)for part in src22('ZL',True)for p,w in part]
 T=[letters(w)for i,w in u if i];Y=[letters(w)for i,w in u if not i]
 (K,n,X,tr,sets),target=positions(T,Y)
 gs,receipt=extractG(Path(sys.argv[2]).read_bytes())
 assert receipt==['47c8e459b6a339d7deb65c8d4129bd1fd8c63108e0d8c4a8f063cf3fcaa64026','8d891df7b8c8f35be08c62a6166ce889050c87d81469c5606f41aee1015ddc90','9323128a09713716dd2968da24067e700e40310d48b5429054192435a5b56691']
 ref=[w for b in gs[:3]for p in b for t in p if (w:=ger(t))]
 N=counts(ref,alphabet)
 source=[len(ref),fp(ref),fp(N),fp(latin38(N))]
 old=fp([source,target])
 assert old=='86cba4e8073cbfffc3be844251e823a6a6011b9746f4c1bc001c83c04b0f45d2'
 k=len(K);L=26;U=sets[1]
 ext=external78([v.encode('ascii').translate(bytes.maketrans(alphabet.encode('ascii'),bytes(range(L)))) for v in ref],L)
 groups,w=groups78(U,k,L)
 assert sum(w)==14050 and len(U)==2400 and k==30
 h=[old,fp([[list(u),c]for u,c,V in groups]),fp(w),len(groups),sum(L**len(V)for u,c,V in groups),fp(ext)]
 return h,(groups,w,ext,L),(tr,U,k)

def prior78(tr,U,k):
 pol=predict(tr,k+1)
 vals=list(map(pol,U))
 pre=[sum(a for a,b in vals),sum(b for a,b in vals),fp(vals),None]
 assert pre==[3087241980,3149012472,'2219ad517ef80859a9d120113d2ab45516694c15767edd13f08fd5b09362b6d0',None]
 return pre
# Exact lower logs, no binary floating-point comparisons.
@lru_cache(maxsize=200000)
def floor78(a,b):
 assert a>0 and b>0
 if a==b:return 0
 if a<b:return -bits(a,b)
 g=math.gcd(a,b);p=a//g;q=b//g
 if q==1 and not p&(p-1):return (p.bit_length()-1)<<16
 return bits(q,p)-1

def lowrow78(c,q):
 # Simple prefix caps and an entropy lower bound with the top-d capacity.
 Q,*r,e=q
 a=sorted([x for x in c[:-1]if x],reverse=True)
 z=c[-1]*floor78(Q,e)
 if not a:return z
 b=sorted(r,reverse=True)+[0]*len(a);n=sum(a);total=0;R=0
 for i,m in enumerate(a,1):
  total+=b[i-1];R+=m*floor78(i*Q,total)
 E=n*floor78(Q,total)+sum(x*floor78(n,x)for x in a)
 return z+max(R,E)

def tight78(c,w,q,fixed):
 # PAV projection followed by discrete lower bounds to two nonnegative remainders.
 Q,*raw,qe=q
 L=len(raw);B=sum(w)
 pos=sorted((i for i,v in enumerate(c[:-1])if v),key=lambda i:(-c[i],i))
 rank=sorted(raw,reverse=True)+[0]*len(pos)
 runs=[]
 for at,j in enumerate(pos):
  runs.append((c[j],rank[at],at,at))
  while len(runs)>1 and runs[-2][0]*runs[-1][1]<=runs[-2][1]*runs[-1][0]:
   n2,d2,_,r=runs.pop();n,d,l,_=runs.pop()
   runs.append((n+n2,d+d2,l,r))
 val=c[-1]*floor78(Q,qe)
 mass=[0]*L
 for i,x in fixed.items():mass[x]+=w[i]
 total=sum(mass)
 for n,(A,R,left,right)in enumerate(runs):
  assert R>0
  a,b=runs[n+1][:2]if n+1<len(runs)else(0,1)
  gap=A*b-a*R
  assert gap>0
  for j in pos[left:right+1]:
   C=c[j];wt=w[j]
   assert wt>0
   val+=C*floor78(A*Q,C*R)
   best=None
   for y in ([fixed[j]]if j in fixed else range(L)):
    m=mass[y]+(0 if j in fixed else wt);M=B-total+mass[y]
    assert 0<m<=M
    top=A*raw[y]*wt;bot=C*R
    if top<bot*m:g=-((-1024*top)//(bot*m))
    elif top>bot*M:g=min(16384,1024*top//(bot*M))
    else:g=1024
    assert 1<=g<=16384
    a1=floor78(1024,g)+(65536*(g-1024)*(1442695 if g>=1024 else 1442696))//(1024*1000000)
    deficit=max(0,rank[right]*m-raw[y]*wt)
    a2=65536*1442695*gap*deficit//(1000000*R*b*m)
    d=C*max(0,a1)+a2
    if best is None or d<best:best=d
   val+=best
 return val

def fid78(u,k,L,ind):
 pos=[ind[x]for x in u if x!=k+1]
 enc=sum(L**i for i in range(len(pos)))
 n=0
 for x in pos:n=L*n+x
 return enc+n

def cheap78(ext,L,d):
 # Unreduced integer rows are used only for the input receipt; canonicalize to cache costs.
 m=len(ext)
 uniq,ids={},[]
 for row in ext:
  g=math.gcd(*row);v=tuple(x//g for x in row)
  ids.append(uniq.setdefault(v,len(uniq)))
 R=[];E=[];Z=[]
 for Q,*r,e in uniq:
  S=0;b=sorted(r,reverse=True)+[0]*d
  rr=[];ee=[]
  for i in range(d):
   S+=b[i]
   rr.append(floor78((i+1)*Q,S))
   ee.append(floor78(Q,S))
  R.append(rr);E.append(ee);Z.append(floor78(Q,e))
 assert max(max(v,default=0)for v in R)<(1<<30) and max(max(v,default=0)for v in E)<(1<<30) and max(Z)<(1<<30)
 return tuple(np.asarray(a,dtype=np.int64)[ids]for a in (R,E,Z))

def shape78(groups,w,ext,L):
 k=len(w);rows=[];scope=[[]for _ in w]
 levels=cheap78(ext,L,max(sum(x>0 for x in c[:-1])for u,c,V in groups))
 grids={}
 R,E,Z=levels
 assert sum(sum(c)for u,c,V in groups)<1000000 and L<60
 for g,(u,c,V)in enumerate(groups):
  pat=tuple(V.index(x)for x in u if x!=k+1)
  if pat not in grids:
   ii=np.arange(L**len(V),dtype=np.int64)
   grid=np.zeros_like(ii)+sum(L**i for i in range(len(pat)))
   for t,p in enumerate(pat):
    grid+=((ii//(L**(len(V)-p-1)))%L)*L**(len(pat)-t-1)
   grids[pat]=grid
  ix=grids[pat]
  a=sorted((x for x in c[:-1]if x),reverse=True)
  z=Z*c[-1]
  if a:
   n=sum(a);d=len(a)
   r=R[:,:d]@np.asarray(a,dtype=np.int64)
   e=E[:,d-1]*n+sum(x*floor78(n,x)for x in a)
   z=z+np.maximum(r,e)
  data=z[ix].copy()
  assert int(data.min())>=0
  rows.append(data)
  for j,i in enumerate(V):
   scope[i].append(data.reshape((L**j,L,L**(len(V)-j-1))))
 return rows,scope

def move78(scope,L):
 for ls in scope:
  d=len(ls)
  if not d:continue
  values=np.array([a.min(axis=(0,2))for a in ls],dtype=np.int64)
  totals=values.sum(axis=0)
  new=totals//d+(np.arange(d)[:,None]<totals%d)
  assert (new.sum(axis=0)==totals).all()
  assert int(new.min(axis=1).sum())==int(totals.min())>=int(values.min(axis=1).sum())
  for t,x in zip(ls,new-values):
   t+=x[None,:,None]

def decode78(flat,V,L):
 return {v:(flat//(L**(len(V)-j-1)))%L for j,v in enumerate(V)}

def minsum78(rows):
 return sum(int(t.min())for t in rows)
def bound78(groups,w,ext,L,depth=8,proof=None):
 k=len(w);rows,scope=shape78(groups,w,ext,L)
 assert sum(int(t.max())for t in rows)<1<<54
 orig=minsum78(rows)
 used=[set()for _ in groups]
 best=orig;log=[]
 if proof:proof(rows,used)
 # Every fixed coordinate extends to a full assignment. All other contributions
 # are nonnegative, so a universal bound on that assignment also bounds the
 # coordinate and all the sums of min-marginals with one common variable fixed.
 worst=(max(r[0].bit_length()for r in ext)+max(1,sum(w)).bit_length()+1)*65536*sum(sum(c)for _,c,_ in groups)
 assert worst<1<<55
 for epoch in range(depth):
  marks=[]
  for g,((u,c,V),t,seen)in enumerate(zip(groups,rows,used)):
   lookup=t.copy()
   assert int(lookup.min())>=0 and int(lookup.max())<worst
   if seen:lookup[list(seen)]=1<<62
   taken=[]
   for _ in range(min(2,len(t)-len(seen))):
    j=int(lookup.argmin())
    assert j not in seen
    lookup[j]=1<<62;taken.append(j);seen.add(j)
   marks.append(taken)
   for j in taken:
    ind=decode78(j,V,L)
    q=ext[fid78(u,k,L,ind)]
    low=lowrow78(c,q);high=tight78(c,w,q,ind)
    t[j]+=max(high-low,0)
  temp=minsum78(rows)
  if proof:proof(rows,used)
  move78(scope if epoch%2==0 else reversed(scope),L)
  out=minsum78(rows)
  if proof:proof(rows,used)
  assert best<=temp<=out
  log.append([temp,out,sum(map(len,marks)),fp(marks)])
  best=out
 return [orig,log,best]

# C82-Q augmented-history lower bounds.
def actions82(groups,w,ext,L,budget=96):
 js=[];extra=[]
 for g,(u,c,V) in enumerate(groups):
  poss=[x for x,f in enumerate(c[:-1]) if f and x not in V]
  j=min(poss,key=lambda x:(-c[x],x)) if poss else -1
  if j>=0 and len(V)==3:
   extra.append((-c[j],g,j))
   j=-1
  js.append(j)
 for cnt,g,j in sorted(extra)[:budget]:js[g]=j
 return js

def pre82(old,op):
 js=actions82(*op);groups,w,ext,L=op
 ii=[g for g,j in enumerate(js) if j>=0]
 return [old,fp(js),len(ii),sum(groups[g][1][js[g]]for g in ii),sum(L**(1+len(groups[g][2]))for g in ii)]

def baseline82(groups,w,ext,L):
 # Retain only the last matrix plus the set of refined row coordinates.
 last=[]
 def keep(t,s):
  last[:]=[t,s]
 raw=bound78(groups,w,ext,L,proof=keep)
 return raw, last

def augment82(op,last,js,proof=None):
 groups,w,ext,L=op
 k=len(w);d0=max(sum(x>0 for x in c[:-1])for u,c,V in groups)
 R,E,Z=cheap78(ext,L,d0)
 # Every score matrix entry or min-marginal sum extends to a complete
 # assignment. With nonnegative rows, the full cost bounds each of them.
 events=sum(sum(c) for u,c,V in groups)
 cap=(max(r[0].bit_length()for r in ext)+max(1,sum(w)).bit_length()+1)*65536*events
 assert cap<1<<55 and events<=1000000 and k<=100
 Q=np.asarray([[floor78(row[0],z)for z in row[1:-1]]for row in ext],dtype=np.int64)
 assert 0<=int(Q.min())<=int(Q.max())<=1<<30
 def fast(c,ids):
  a=sorted([v for v in c[:-1]if v],reverse=True);d=len(a)
  z=Z[ids]*c[-1]
  if a:
   n=sum(a)
   A=R[ids,:d]@np.asarray(a,dtype=np.int64)
   B=E[ids,d-1]*n+sum(x*floor78(n,x)for x in a)
   z+=np.maximum(A,B)
  return z
 init,used=last
 new=[];scopes=[[]for _ in w];axes=[]
 for g,((u,c,V),j) in enumerate(zip(groups,js)):
  F=V+((j,)if j>=0 else ())
  N=L**len(V)
  M=L if j>=0 else 1
  ticks=np.arange(N,dtype=np.int64)
  x=[((ticks//(L**(len(V)-1-t)))%L)[:,None]for t in range(len(V))]
  if j>=0:x.append(np.arange(L,dtype=np.int64)[None,:])
  ids=np.zeros_like(ticks)
  for h in u:
   if h!=k+1:ids=ids*L+x[V.index(h)].ravel()+1
  assert np.min(ids)>=0 and np.max(ids)<len(ext)
  base=fast(c,ids)
  for r in sorted(used[g]):
   vv=decode78(r,V,L)
   raw=ext[ids[r]]
   assert int(base[r])==lowrow78(c,raw)
   base[r]=max(int(base[r]),tight78(c,w,raw,vv))
  residual=[cnt if t not in F else 0 for t,cnt in enumerate(c)]
  B=np.broadcast_to(fast(residual,ids)[:,None],(N,M)).copy()
  for p,i in enumerate(F):
   if not c[i]:continue
   other=[q for q in range(len(F))if p!=q]
   mask=0
   for b,o in enumerate(other):mask=mask+((x[p]==x[o]).astype(np.uint8)<<b)
   lut=[]
   for index in range(1<<len(other)):
    mass=w[i]+sum(w[F[o]] for b,o in enumerate(other) if index>>b&1)
    lut.append(floor78(mass,w[i]))
   assert min(lut)>=0 and max(lut)<1<<30
   B+=c[i]*(Q[ids[:,None],x[p]]+np.asarray(lut,dtype=np.int64)[mask])
  assert np.min(B)>=0 and np.max(B)<=cap
  t=init[g]
  if proof:proof('row',g,F,base,B)
  B-=base[:,None]
  np.maximum(B,0,out=B)
  B+=t[:,None]
  hi=int(B.max())
  assert hi<=cap
  # Keep small factors compact. Promote if a future update could overflow.
  r=B.ravel()
  if hi<2**31:r=r.astype(np.int32)
  new.append(r)
  axes.append(F)
  for p,i in enumerate(F):scopes[i].append((g,p))
  init[g]=None
 return new,axes,scopes,cap

def sweep82(rows,axes,scopes,cap,L,order):
 for i in order:
  inc=scopes[i];d=len(inc)
  if not d:continue
  def view(g,p):
   return rows[g].reshape(L**p,L,L**(len(axes[g])-1-p))
  v=np.array([view(g,p).min(axis=(0,2))for g,p in inc],dtype=np.int64)
  total=v.sum(axis=0)
  assert v.min()>=0 and total.max()<=cap
  alloc=total//d+(np.arange(d)[:,None]<total%d)
  assert (alloc.sum(axis=0)==total).all() and alloc.min(axis=1).sum()==total.min()>=v.min(axis=1).sum()
  for h,(g,p) in enumerate(inc):
   delta=alloc[h]-v[h]
   if rows[g].dtype==np.int32 and int(rows[g].max())+int(delta.max())>=2**31:
    rows[g]=rows[g].astype(np.int64)
   if rows[g].dtype==np.int32:
    # delta >= -v >= -INT_MAX and positive delta bounded by precheck above.
    delta=delta.astype(np.int32)
   a=view(g,p);a+=delta[None,:,None]

def bound82(op,last,js,prior,proof=None):
 L=op[-1]
 rows,axes,scopes,cap=augment82(op,last,js,proof)
 moves=[minsum78(rows)]
 if proof:proof('check',rows,axes)
 for epoch in range(8):
  order=list(range(len(scopes)))[::(-1 if epoch&1 else 1)]
  sweep82(rows,axes,scopes,cap,L,order)
  moves.append(minsum78(rows))
  assert moves[-1]>=moves[-2]
  if proof:proof('check',rows,axes)
 return [moves[0],moves[1:],moves[-1],moves[-1]>prior]

def toys82():
 import random
 rand=random.Random(82)
 check=Counter()
 outcomes=[]
 for trial in range(17):
  L=2+trial%2;k=4 if trial%3 else 5
  ref=[bytes(rand.choices(range(L),k=rand.randrange(1,7)))for _ in range(26)]
  ty=[bytes(rand.choices(range(k-1 if trial%2 else k),k=rand.randrange(1,8)))for _ in range(11)]
  ty+=[bytes(v)for v in [(0,1,2,3),(0,1,2,1),(2,0,2),(1,1,1,1),(),(0,)]]
  ext=external78(ref,L);gs,w=groups78(ty,k,L)
  op=(gs,w,ext,L)
  js=actions82(*op,0 if trial%2 else 96)
  check['excluded']+=sum(j<0 and any(x not in V and c[x]for x in range(k))for (u,c,V),j in zip(gs,js))
  check['unused']+=sum(v==0 for v in w)
  b,last=baseline82(*op)
  check['active']+=sum(j>=0 for j in js)
  allx=list(product(range(L),repeat=k))
  expected=[0]*len(allx)
  def idx(row,x):return sum(x[v]*L**b for b,v in enumerate(reversed(row)))
  def proof(kind,*args):
   if kind=='row':
    g,F,base,B=args
    u,c,V=gs[g]; j=js[g]
    check['EOS']+=int(not any(c[:-1]))
    check['repeat']+=int(len(V)<len([z for z in u if z!=k+1]))
    check['known']+=int(any(c[i]for i in V))
    for local in product(range(L),repeat=len(F)):
     m=dict(zip(F,local)); ix=idx(V,m)
     raw=ext[fid78(u,k,L,m)]
     rem=list(c); direct=0
     for i in F:
      p=raw[1+m[i]]
      wt=sum(w[v]for v in F if m[v]==m[i])
      if c[i]:
       direct+=c[i]*(floor78(raw[0],p)+floor78(wt,w[i]))
       check['collision']+=int(wt>w[i])
      rem[i]=0
     assert int(B[ix,m[j]if j>=0 else 0])==direct+lowrow78(rem,raw)
     check['local']+=1
    for z,a in enumerate(allx):
     ix=idx(V,a)
     bound=max(int(base[ix]),int(B[ix,a[j]if j>=0 else 0]))
     q=ext[fid78(u,k,L,dict(enumerate(a)))]
     p=Fraction(q[-1],q[0])**c[-1]
     for i,C in enumerate(c[:-1]):
      if C:p*=Fraction(q[1+a[i]]*w[i],q[0]*sum(w[b]for b in range(k)if a[b]==a[i]))**C
     assert bound<=floor78(p.denominator,p.numerator)
     expected[z]+=bound
     check['full']+=1
   else:
    rows,axes=args
    for z,a in enumerate(allx):
     assert expected[z]==sum(int(t[idx(F,a)])for t,F in zip(rows,axes))
     check['preserved']+=1
  v=bound82(op,last,js,0,proof)
  assert b[-1]<=v[0]<=v[-2]<=min(expected)
  outcomes.append([v[:-1],min(expected)])
 assert min(check.values())>0
 return [dict(check),fp(outcomes)]
def main82():
 toy=toys82()
 pre,op,prior=intake78()
 early=[toy,pre82(pre,op)]
 print(stable(early),end='',flush=True)
 assert fp(early)=='8e1e5206a77797e4208a8dd981fd72af3be19b8c090ca9ac1392eb7e145925c0'
 d=prior78(*prior)
 raw,last=baseline82(*op)
 old=[d,fp([*raw,raw[-1]>d[1]])]
 assert old[-1]=='ce2d8a5696ef1547c995ee520c4bfb3ffa22efa28154087696d10e30069b2d76'
 print(stable(old),end='',flush=True)
 assert fp(old)=='5dd42737158a88d430129c3ea4ca05a73e853ccf669fb900f1a5e67b3f58a8da'
 assert pre82(pre,op)==early[1] and raw[-1]==2387192305
 new=bound82(op,last,actions82(*op),d[1])
 assert new[0]>=raw[-1]
 print(stable(new),end='',flush=True)
main82()

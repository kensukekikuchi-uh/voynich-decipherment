from pathlib import Path
import csv, json,re,hashlib,sys,math
from collections import Counter,defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product
if __name__ != "__main__" or len(sys.argv)!=2 or not __debug__:
 raise SystemExit("Use python3 -I -B replay.py INPUT_ROOT, without optimization flags.")
R=Path(sys.argv[1])
def h5(x):return hashlib.sha256(x.encode('ascii')if isinstance(x,str)else x).hexdigest()
def stable(x):return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n'
FNS={'ZL':'ZL3b-n.txt','IT':'structure/IT2a-n.txt','RF':'calendar/RF1b-er.txt'}
for e,h in zip(FNS,['bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2']):
 assert h5((R/FNS[e]).read_bytes())==h
def letters(w):return tuple(re.findall('ckh|cth|cph|cfh|ch|sh|[a-z]',w))
H={}
for ln in (R/'ZL3b-n.txt').read_text(encoding='utf-8').splitlines():
 a=re.match(r'^<(f\d+[rv]\d*)>\s+<!',ln)
 if a:H[a[1]]=dict(re.findall(r'\$(\w)=([\w?@]+)',ln))


def unit(u):
 if u.startswith('qok'):return 'Q'
 if u.startswith('ok'):return 'K'
 if u.startswith('ot'):return 'O'
 if any(p in u for p in ('chedy','shedy','chey','shey')):return 'C'
 if 'aiin'in u or 'ain'in u:return 'A'
 return 'X'

from typing import NamedTuple
from itertools import combinations
from math import comb
sys.set_int_max_str_digits(50000)
class Word(NamedTuple):
 k:str;f:str;p:str;q:str;loc:str;g:int;i:int;n:int;w:str;c:str;first:str;last:str;le:int
def token(f,n,g,i,w,j,t):
 loc=f+'.'+n
 k=loc+'.w'+str(j+1)
 p=H[f]['Q']+H[f]['B']
 good=bool(re.fullmatch(r'[a-z]+',w))
 a=letters(w)if good else ('?',)
 if good:assert ''.join(a)==w
 return Word(k,f,p,H[f]['Q'],loc,g,i,t,w,unit(w)if good else '-',a[0],a[-1],len(a)if good else 0)
def raw07(e):
 allpos={};loci=set()
 for no,line in enumerate((R/FNS[e]).read_text(encoding='utf-8').splitlines(),1):
  m=re.match(r'^<(f\d+[rv]\d*)[.]([^.,]+),.P0>(.*)',line)
  if not m:continue
  f,n,s=m.groups()
  assert (f,n)not in loci
  loci.add((f,n));j=0
  for g,seg in enumerate(re.split(r'<[-~]>',s)):
   v=[t for t in re.split(r'[.\s]+',re.sub('<[^>]*>','',seg))if t]
   for i,w in enumerate(v):
    z=token(f,n,g,i,w,j,len(v));assert z.k not in allpos
    allpos[z.k]=z;j+=1
 return list(allpos.values()),len(loci)


import os, string, bisect
import decimal as dec
from functools import cache

import decimal as dec
abc=string.ascii_lowercase
MS='BLRNFO'
KK=tuple(abc)+tuple(a+b for a in abc for b in abc)
Kidx={k:j for j,k in enumerate(KK)}
cmpr='BLRFO'
def edge(w):return w if len(w)<2 else w[0]+w[-1]
def hv(a,b):
 x=letters(a);y=letters(b)
 return (('',''),(x[-1],''),('',y[0]),(x[-1],y[0]),(x[0],y[-1]),(y[0],x[-1]))

def runs(ed):
 return from_x(raw07(ed)[0])
def from_x(X):
 prev=None;RS=[]
 for x in X:
  if x.c=='-':
   prev=None;continue
  gid=(x.f,x.loc,x.g)
  if prev!=gid:RS.append([])
  RS[-1].append(x);prev=gid
 return tuple([[r for r in RS if int(r[0].p[1:])%2==a]for a in [1,0]])
def edge_counts(ed):
 o=[]
 for L in runs(ed):
  tags=[[w.k,w.p,w.i,w.n]for r in L for w in r]
  l=sum(map(len,L));m=len(L);p=sum(max(len(x)-2,0)for x in L)
  t=Counter(sum(int(x.i%2==1) for x in r[1:-1])for r in L)
  u=Counter(sum(int(x.i%2==0) for x in r[1:-1])for r in L)
  o.append([l,m,l-m,p,max(map(len,L)),max(t),max(u),[sum(v for k,v in c.items()if k>=2)for c in [t,u]],h5(stable(tags))])
 return o

class Body:
 def __init__(self,S):
  self.hist={};self.dist={};self.L=defaultdict(Counter);self.R=defaultdict(Counter);V=Counter()
  self.states=set();self.J=set()
  for a,t,b in S:
   V[t]+=1;j=t[-1]
   for mode,(x,y)in zip(MS,hv(a,b)):
    if x:self.L[mode,x][t[0]]+=1
    if y:self.R[mode,y][t[-1]]+=1
   for l in range(1,len(t)):
    r=('^'+t[:l])[-3:]
    c=0 if l==len(t)-1 else ord(t[l])-96
    for i in range(len(r)+1):
     h=r[len(r)-i:]
     self.states.add(h);self.J.add((j,h))
     for z in [('',h),(j,h)]:
      freq=self.hist.setdefault(z,[0]*27)
      freq[c]+=1
  self.V=V;self.N=n=len(S)
  self.type=Counter(edge(t) for a,t,b in S);self.si=s=sum(len(t)==1 for a,t,b in S)
  self.I=C=Counter(t[0]for a,t,b in S);self.E=D=Counter(t[-1]for a,t,b in S)
  self.bs=bs=[];den=(n+2)*(n+26)**2
  for k in KK:
   i=k[0];j=k[-1]
   m=(s+1)*(C[i]+1)*(n+26) if len(k)==1 else (n+1-s)*(C[i]+1)*(D[j]+1)
   bs.append(self.type[k]*den+64*m)
  assert sum(bs)==(n+64)*den and min(bs)>0
  self.entries={};self.factors={}
 def plane(self,h,j):
  key=(j,h)
  if key not in self.dist:
   P=[1]*27;den=27
   for k in range(len(h)+1):
    hh=h[len(h)-k:]
    for y in ('',j):
     d=self.hist.get((y,hh))
     if d is None:continue
     P=[x*den+16*n for x,n in zip(d,P)]
     den*=sum(d)+16
   g=math.gcd(*P)
   assert den==sum(P) and min(P)>0
   P=[i//g for i in P];den//=g
   ray=tuple(sorted(((P[i+1],c)for i,c in enumerate(abc)),reverse=True))
   self.dist[key]=den,tuple(P),ray
  return self.dist[key]
 def cond(self,w):
  top=bot=1
  for l in range(1,len(w)):
   d,v,c=self.plane(('^'+w[:l])[-3:],w[-1])
   x=0 if l+1==len(w)else ord(w[l])-96
   top*=v[x];bot*=d
  return Fraction(top,bot)

from itertools import accumulate,permutations
alph='$'+abc
QBASE=1<<80
TMAX=1<<112
HALF=TMAX>>1
QTR=TMAX>>2
def oi(c):return ord(c)-97
def flip(run,mode):return run[::-1] if mode=='T' else run
def table(tr,mode):
 N=0;A=[0]*26;C=[0]*26;Z=[[0]*26 for _ in abc]
 for x in tr:
  run=flip(x,mode)
  for a,b in zip(run,run[1:]):
   i=oi(b[0]);j=oi(a[-1]);A[j]+=1;C[i]+=1;Z[j][i]+=1;N+=1
 W=[[4096]*26 for _ in abc]
 if mode!='B' and N:
  for j in range(26):
   for i in range(26):
    D=A[j]*C[i]+N
    W[j][i]=max(1,(2*(1+Z[j][i])*N*4096+D)//(D*2))
 return W,Z
def quant(P):
 n=sum(P);d=len(P);x=QBASE-d
 a=tuple(i+x*z//n for i,z in enumerate(accumulate(P,initial=0)))
 assert a[-1]==QBASE and min(P)>0
 return a
class Chain:
 def __init__(self,body,tr,mode,limit):
  self.mode=mode;self.b=body
  self.W,self.Z0=table(tr,mode);self.limit=limit
  self.H=[[1]*26];self.Z=[1]
  self.kcdf={};self.icdf={}
  self.tags=tuple((oi(k[0]),oi(k[-1]),v)for k,v in zip(KK,body.bs))
  for i in range(limit):
   U=[0]*26;h=self.H[-1]
   for f,g,v in self.tags:U[f]+=v*h[g]
   self.Z.append(sum(U));self.H.append([sum(x*y for x,y in zip(ur,U))for ur in self.W])
  # Recheck using the left-end distribution extended forward.
  L=[0]*26
  for i in range(1,limit+1):
   U=[sum(v*w[f] for v,w in zip(L,self.W))for f in range(26)] if i>1 else [1]*26
   L=[0]*26
   for f,g,v in self.tags:L[g]+=U[f]*v
   assert sum(L)==self.Z[i]
   if self.mode=='B':assert self.Z[i]==sum(body.bs)**i*4096**(i-1)
 def kdist(self,j,r):
  h=self.H[r]
  return tuple(v*h[g]*(self.W[j][f]if j>=0 else 1)for f,g,v in self.tags)
 def kgrid(self,j,r):
  k=j,r
  if k not in self.kcdf:
   P=self.kdist(j,r);assert sum(P)==(self.Z[r+1]if j<0 else self.H[r+1][j])
   self.kcdf[k]=quant(P)
  return self.kcdf[k]
 def igrid(self,j,h):
  k=j,h
  if k not in self.icdf:self.icdf[k]=quant(self.b.plane(h,j)[1])
  return self.icdf[k]
 def header(self):
  return {'b':h5(stable(self.b.bs)),'W':h5(stable(self.W)),'Z':h5(stable([str(n)for n in self.Z[1:]])),'O':h5(stable(self.Z0)),'mode':self.mode}
class Tape:
 def __init__(self,stream=None):
  self.lo=0;self.hi=TMAX-1;self.h=0;self.n=0;self.parts=[]
  self.rd=stream is not None
  if self.rd:
   self.x=0;self.seq=stream
   for i in range(112):self.x=2*self.x+self.pull()
  self.events=0
 def pull(self):
  pos=self.n;self.n+=1
  return int(self.seq[pos]) if pos<len(self.seq)else 0
 def emit(self,x):
  self.parts.append(str(x)+str(1-x)*self.h);self.h=0
 def token(self,grid,code=None):
  self.events+=1
  w=self.hi-self.lo+1
  assert w>QTR
  if self.rd:
   assert code is None and self.lo<=self.x<=self.hi
   target=((self.x+1-self.lo)*QBASE-1)//w
   code=bisect.bisect_right(grid,target)-1
  a=grid[code];b=grid[code+1];assert 0<=a<b<=QBASE
  self.hi=self.lo+(w*b>>80)-1
  self.lo+=w*a>>80
  if self.rd:assert self.lo<=self.x<=self.hi
  while True:
   if self.hi<HALF:
    c=0
    if not self.rd:self.emit(0)
   elif self.lo>=HALF:
    c=HALF
    if not self.rd:self.emit(1)
   elif self.lo>=QTR and self.hi<HALF+QTR:
    self.h+=1;c=QTR
   else:break
   self.lo=(self.lo-c)<<1;self.hi=((self.hi-c)<<1)+1
   if self.rd:self.x=((self.x-c)<<1)+self.pull()
  return code
 def finish(self):
  self.h+=1;self.emit(int(self.lo>=QTR))
  return ''.join(self.parts)
def encode(chain,corpus):
 t=Tape()
 for seg in corpus:
  r=len(seg);j=-1
  for w in flip(seg,chain.mode):
   r-=1
   t.token(chain.kgrid(j,r),Kidx[edge(w)])
   for l in range(1,len(w)):
    t.token(chain.igrid(w[-1],('^'+w[:l])[-3:]),0 if l+1==len(w) else ord(w[l])-96)
   j=oi(w[-1])
 return t.finish(),t.events
def decode(chain,sizes,payload):
 t=Tape(payload)
 out=[]
 for s in sizes:
  j=-1;row=[]
  for r in reversed(range(s)):
   k=KK[t.token(chain.kgrid(j,r))]
   x=k[0]
   if len(k)==2:
    while True:
     z=t.token(chain.igrid(k[-1],('^'+x)[-3:]))
     if z==0:break
     x+=alph[z]
    x+=k[-1]
   row.append(x)
   j=oi(k[-1])
  out.append(flip(row,chain.mode))
 return out,t.events,t.n
def perm(mx):
 d=len(mx)
 a={0:1}
 for row in mx:
  b=defaultdict(int)
  for mask,v in a.items():
   for j,u in enumerate(row):
    if not(mask>>j&1):b[mask|(1<<j)]+=v*u
  a=b
 return a[(1<<d)-1]
def ryser(mx):
 n=len(mx)
 return sum((-1)**(n-s.bit_count())*math.prod(sum(row[j]for j in range(n)if s>>j&1)for row in mx)for s in range(1<<n))
def diag(W,v,start,p):
 K=[i for i in range(1,len(v)-1) if (start+i)%2==p]
 # orientation is already chosen before call; negative or positive displacement
 # has same parity. Positions still use the original segment coordinate.
 def cr(a,b):return W[oi(a[-1])][oi(b[0])]
 def prod(r):return math.prod(cr(a,b) for a,b in zip(r,r[1:]))
 mat=[[cr(v[i-1],v[j])*cr(v[j],v[i+1])for j in K]for i in K]
 d=len(K);V=perm(mat)
 if d<7:assert V==ryser(mat)
 U=math.prod(row[i]for i,row in enumerate(mat))
 rev=math.prod(row[d-1-i]for i,row in enumerate(mat))
 ar=v.copy()
 for i,j in zip(K,reversed(K)):ar[i]=v[j]
 assert prod(ar)*U==prod(v)*rev and Counter(ar)==Counter(v)
 if d<=1:assert U==V
 return d,U,V,rev
def makebody(tr):
 # own C21-A base and interior kernel, no external factors are used
 # for D; replicate singleton input as dummy flank labels for the unused tables
 return Body([(w,w,w)for t in tr for w in t])
def inputsD(ed):
 tr,ev=runs(ed)
 a=set(w.p for t in tr for w in t);b=set(w.p for t in ev for w in t)
 assert not a&b
 y=[[w.w for w in t] for t in tr]
 assert all(v[i-1].i+1==v[i].i for v in tr+ev for i in range(1,len(v)))
 S=makebody(y);m=max(map(len,ev))
 C={mode:Chain(S,y,mode,m)for mode in 'BFT'}
 hdr={k:x.header()for k,x in C.items()}
 receipt=dict(ed=ed,counts=edge_counts(ed),training=h5(stable(y)),inside=h5(stable(sorted(S.hist.items()))),heads=hdr)
 return y,ev,C,receipt

def overall(cd):
 ans={}
 for u in ('base','reverse','D1','D2','P1','P2'):
  ok=[]
  for edition in ('ZL','IT','RF'):
   dat=cd[edition]
   idx={'base':6,'reverse':7,'D1':8,'D2':9,'P1':10,'P2':11}[u]
   actual=dat['group']['all'][idx]
   worst=min(r[idx] for k,r in dat['group'].items()if k.startswith('cut:'))
   checks=[actual>=8,worst>0]if edition=='ZL' else [actual>0]
   if u in ('base','reverse'):
    tgt=dat['bits']['B'if u=='base'else 'T']['bits']-dat['bits']['F']['bits']
    checks.append(tgt>0 if edition=='ZL' else tgt>=0)
   ok+=checks
  ans[u]=[all(ok),ok]
 ans['chain']=all(ans[u][0]for u in ('base','reverse'))
 ans['order']=all(ans[u][0]for u in ('D1','D2','P1','P2'))
 return ans
def streamfresh(corpus,tr,send):
 a,e=encode(send,corpus)
 sizes=list(map(len,corpus))
 recv=Chain(makebody(tr),tr,send.mode,max(sizes))
 assert recv.header()==send.header()
 out,events,n=decode(recv,sizes,a)
 assert events==e and corpus==out
 assert sum(sum(max(1,len(w))for w in r)for r in corpus)==e
 assert n==len(a)+110
 assert encode(recv,out)==(a,e)
 return dict(bits=len(a),events=e,padded=n-len(a),payload=h5(a),recovered=h5(stable([h5(w)for run in out for w in run])))
def studyD(ed,seal):
 y,ev,C,hdr=inputsD(ed)
 assert hdr==seal
 all_t=[[m.w for m in r]for r in ev]
 bits={k:streamfresh(all_t,y,model)for k,model in C.items()}
 assert len(set(x['recovered']for x in bits.values()))==1
 d=dec.Decimal;dec.getcontext().prec=52
 ld=d(2).ln()
 @cache
 def log(n):return d(n).ln()/ld
 def pbits(p):return log(p.denominator)-log(p.numerator)
 def fbits(x):return math.log2(x.denominator)-math.log2(x.numerator)
 body=C['B'].b
 W=[];DIA=[]
 for slot,r in zip(ev,all_t):
  b0=Fraction(math.prod(body.bs[Kidx[edge(w)]]for w in r),sum(body.bs)**len(r))
  b1=math.prod((body.cond(w)for w in r),start=Fraction(1))
  total=pbits(b0)+pbits(b1)
  estimates=[];pieces=[];dg=[]
  for mode in 'BFT':
   chain=C[mode];seq=flip(r,mode)
   t=math.prod(chain.W[oi(x[-1])][oi(z[0])]for x,z in zip(seq,seq[1:]))
   n=math.prod(body.bs[Kidx[edge(w)]] for w in seq)
   factors=Fraction(n*t,chain.Z[len(seq)])
   # re-evaluate via actual sequence of conditionals
   pr=Fraction(1)
   for idx,w in enumerate(seq):
    j=oi(seq[idx-1][-1])if idx else -1
    l=len(seq)-1-idx
    d0=chain.H[l+1][j]if idx else chain.Z[l+1]
    num=body.bs[Kidx[edge(w)]]*chain.H[l][oi(w[-1])]*(chain.W[j][oi(w[0])]if idx else 1)
    pr*=Fraction(num,d0)
   assert pr==factors
   est=pbits(factors*b1)
   e1=12*(len(r)-1)-log(t)
   e2=log(chain.Z[len(r)])-len(r)*log(sum(body.bs))-12*(len(r)-1)
   assert abs(est-total-e1-e2)<d('1e-44')
   assert abs(float(est)-fbits(pr*b1))<1e-8
   estimates.append(est)
   if mode=='B':
    assert abs(est-total)<d('1e-44')
    continue
   pieces+= [e1,e2]
   for parity in [1,0]:
    delta=diag(chain.W,seq,slot[-1 if mode=='T' else 0].i,parity)
    width,num,den,rev=delta
    DIA.append([slot[0].k,mode,parity,*delta])
    G=Fraction(num*math.factorial(width),den)
    assert abs(float(pbits(G))-fbits(G))<1e-10
    dg.append(-pbits(G))
  b,f,t=estimates
  fo,fe,to,te=dg
  W.append((slot[0].p,slot[0].q,[d(1),d(len(r)),d(len(r)-1),b,f,t,b-f,t-f,fo,fo-to,fe,fe-te,pbits(b0),pbits(b1),*pieces,to,te]))
 G=defaultdict(list)
 qs=sorted(set(q for p,q,row in W))
 for p,q,row in W:
  G['all'].append(row);G['p:'+p].append(row)
  for z in qs:
   if z!=q:G['cut:'+z].append(row)
 group={k:[round(float(sum(x)),12)for x in zip(*rows)]for k,rows in G.items()}
 for j,m in enumerate('BFT'):
  assert abs(bits[m]['bits']-group['all'][3+j])<2.00001
 for idx in range(len(group['all'])):
  assert abs(sum(v[idx]for k,v in group.items()if k.startswith('p:'))-group['all'][idx])<1e-8
 return dict(group=group,bits=bits,parity=h5(stable(DIA)),nrows=len(DIA),precision=52)
def dtest():
 probe=[Word('A'+str(i),'f','Q2','Q','f.1',int(i>=6),i,8,t,('X'if t!='?'else '-'),t[0],t[-1],1)for i,t in enumerate('?ab?cda?')]
 assert [[z.w for z in r]for r in from_x(probe)[1]]==[['a','b'],['c','d'],['a']]
 train=[['a','a','c','ct','ba','b'],['x','y','z','y'],['qoi','cthy','y','y','y'],['m','al','al','d','x']]
 data=[[x]for x in abc]+[['y','b','x','a','b'],['a','a','a'],['q'*150,'defgklmno','xyz']]
 dirs={};n=0
 A=makebody(train);kk=[0,1,26,27,52,53]
 for method in 'BFT':
  model=Chain(A,train,method,max(map(len,data)))
  dirs[method]=streamfresh(data,train,model)
  for mode in ('one','two'):
   kset=range(len(KK));l=1 if mode=='one'else 2
   z=sum(math.prod(A.bs[x]for x in seq)*math.prod(model.W[oi(KK[p][-1])][oi(KK[q][0])]for p,q in zip(seq,seq[1:]))for seq in product(kset,repeat=l))
   assert z==model.Z[l]
   n+=len(KK)**l
  xt=[(model.tags[k])for k in kk]
  bot=[1]*26
  for l in range(1,6):
   mark=sum(math.prod(u[2]for u in ts)*math.prod(model.W[p[1]][q[0]]for p,q in zip(ts,ts[1:]))for ts in product(xt,repeat=l))
   alt=sum(c*bot[g]for f,g,c in xt)
   assert mark==alt
   bot=[sum(c*bot[g]*W[f]for f,g,c in xt)for W in model.W]
   n+=len(xt)**l
  for x in data:diag(model.W,x,1,0);diag(model.W,x,1,1)
 cases=0
 for sz in range(8):
  for tag in range(5):
   l=[[((i+2)*(j+1)+tag*13)%14+1 for i in range(sz)]for j in range(sz)]
   z=sum(math.prod(u[j]for u,j in zip(l,p))for p in permutations(range(sz)))
   assert z==ryser(l)==perm(l);cases+=1
 # Unequal rational intervals, strict boundary points and extreme quantization.
 for y in ([1,1],[1,10**200,1],[1]*27,[1]*702):
  h=quant(y);t=Tape();seq=list(range(len(y)))+list(range(len(y)))[::-1]
  for i in seq:t.token(h,i)
  k=Tape(t.finish())
  assert seq==[k.token(h)for i in seq]
 return dict(strings=n,perms=cases,arithmetic=dirs)
def preD():
 return {'prep':{e:inputsD(e)[3]for e in FNS},'toy':dtest()}

def project(z):
 return {"bits":z["bits"],"parity_sha256":z["parity"],"rows":z["nrows"],"overall":z["group"]["all"],"omit_min":[min(r[i]for k,r in z["group"].items()if k.startswith("cut:"))for i in range(6,12)]}
def short(x):
 if isinstance(x,dict):return {k:short(v)for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [short(i)for i in x]
 if isinstance(x,float):return round(x,6)
 return x

def report(summary):
 return short(dict(test='C21-D',editions={e:project(t)for e,t in summary.items()},gates=overall(summary)))

pre=preD()
data={e:studyD(e,pre["prep"][e])for e in FNS}
print(json.dumps(report(data),sort_keys=True,indent=2,ensure_ascii=True))

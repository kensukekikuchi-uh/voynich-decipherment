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
for ln in (R/'ZL3b-n.txt').read_text().splitlines():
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
 for no,line in enumerate((R/FNS[e]).read_text().splitlines(),1):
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
def makebody(tr):
 # own C21-A base and interior kernel, no external factors are used
 # for D; replicate singleton input as dummy flank labels for the unused tables
 return Body([(w,w,w)for t in tr for w in t])

import os,random
from decimal import Decimal
def ints(P):
 c=quant(P)
 v=[b-a for a,b in zip(c,c[1:])]
 assert min(v)>0 and sum(v)==QBASE
 return tuple(v)
class Lang23:
 def __init__(self,tr):
  self.I={};self.cfg={};self.M=makebody(tr)
  self.first=ints(self.M.bs)
  n=self.M.N;r=len(tr)
  assert n>r
  learned={}
  for m in 'BFV':
   W,_=table(tr,'T' if m=='V' else m)
   w=[]
   for j in range(26):
    s=[b*W[j][oi(k[0])]for b,k in zip(self.M.bs,KK)]
    w.append(ints([r*sum(s)]+[(n-r)*v for v in s]))
   self.cfg[m]=w
   learned[m]={'W':h5(stable(W)),'Q':h5(stable(w))}
  self.signature={'b':h5(stable(self.M.bs)),'i':h5(stable(sorted(self.M.hist.items()))),'q0':h5(stable(self.first)),'kernels':learned}
 def interior(self,h,end):
  sig=h,end
  if sig not in self.I:self.I[sig]=ints(self.M.plane(h,end)[1])
  return self.I[sig]
 def components(self,x):
  # left border, one candidate per possible final character index
  # cache up to three immediately preceding characters; after saturation
  # they no longer depend on the left edge for this internal letter.
  out=[];m=len(x)
  for start in range(m):
   row=[(Kidx[x[start]],1)]
   products={};updated={}
   for end in range(start+1,m):
    z=x[end];j=updated.get(z,start+1)
    v=products.get(z,1)
    while j<end:
     h=('^'+x[max(j-3,start):j])[-3:]
     v*=self.interior(h,z)[oi(x[j])+1]
     j+=1
    updated[z]=end;products[z]=v
    h=('^'+x[max(end-3,start):end])[-3:]
    row.append((Kidx[x[start]+z],v*self.interior(h,z)[0]))
   out.append(row)
  return out
 def layout(self,x,comp,mode):
  arr=[]
  for i,row in enumerate(comp):
   w=self.cfg[mode][oi(x[i-1])] if i else self.first
   arr.append([v*w[k+int(i>0)] for k,v in row])
  return arr,self.cfg[mode][oi(x[-1])][0]
 def direct(self,x,mode,cuts):
  last=0;z=1
  for j in range(1,len(x)+1):
   if j<len(x)and cuts[j-1]=='0':continue
   w=x[last:j];k=Kidx[edge(w)]
   z*= self.first[k]if not last else self.cfg[mode][oi(x[last-1])][k+1]
   for j0 in range(1,len(w)):
    h=('^'+w[:j0])[-3:]
    q=0 if j0==len(w)-1 else oi(w[j0])+1
    z*=self.interior(h,w[-1])[q]
   last=j
  return z*self.cfg[mode][oi(x[-1])][0]
def solve23(A,stop):
 m=len(A)
 # forward
 S=[1]+[0]*m;V=S.copy();T=S.copy();code=[0]*(m+1)
 for j in range(1,m+1):
  for i in range(j):
   a=A[i][j-i-1]
   S[j]+=a*S[i]
   gain=a*V[i]
   tag=(code[i]|(int(i>0)<<(m-i)))
   if gain>V[j]: V[j]=gain;T[j]=T[i];code[j]=tag
   elif gain==V[j]: T[j]+=T[i];code[j]=min(code[j],tag)
 # backward
 D=[0]*m+[stop];bp=D.copy();cnt=[0]*m+[1];bits=['']*(m+1)
 for i in range(m-1,-1,-1):
  for j in range(i+1,m+1):
   a=A[i][j-i-1]
   D[i]+=a*D[j]
   gain=a*bp[j]
   if gain>=bp[i]:
    tag=('0'*(j-i-1))+('1' if j<m else '')+bits[j]
    if gain>bp[i]:bp[i]=gain;cnt[i]=cnt[j];bits[i]=tag
    else:cnt[i]+=cnt[j];bits[i]=min(bits[i],tag)
 assert D[0]==S[m]*stop and cnt[0]==T[m] and bp[0]==V[m]*stop
 assert len(bits[0])==m-1 and (int('0'+bits[0],2)<<1)==code[m]
 marg=[S[i]*D[i]for i in range(1,m)]
 assert all(0<v<D[0] for v in marg)
 return bits[0],bp[0],D[0],cnt[0],marg
def exams23():
 lines=[['a','baa','ac'],['a','aac','cb'],['a'],['b','ea','bcz','i'],['b','foo','bar'],['y','dog','and','cat','a','dog','ou']]
 c=Lang23(lines);nq=0;npath=0
 for x in ['a','b','ee','aba','abaaba','eabcacab','xzyactrp','kalaoomeh','aaaaiinaaar','qokainyyiin']:
  p=c.components(x)
  for mode in 'BFV':
   A,s=c.layout(x,p,mode)
   bit,maxv,part,n,pm=solve23(A,s)
   test={''.join(b):c.direct(x,mode,''.join(b))for b in product('01',repeat=len(x)-1)}
   win=[k for k,v in test.items() if v==max(test.values())]
   assert maxv==max(test.values())and bit==min(win)and len(win)==n and part==sum(test.values())
   assert pm==[sum(v for k,v in test.items()if k[i]=='1')for i in range(len(x)-1)]
   nq+=1;npath+=len(test)
 for m in range(1,13):
  A=[[1]*(m-j)for j in range(m)]
  z=solve23(A,1);assert z==('0'*(m-1),1,1<<(m-1),1<<(m-1),[1<<(m-2)]*(m-1)if m>1 else [])
 return dict(toys=nq,paths=npath,constant=12)
def X23(ed):
 a,b=runs(ed)
 tr=[[z.w for z in r]for r in a]
 L=[[''.join(z.w for z in r),r[0].p,r[0].q]for r in b]
 assert all(x==(lambda w:''.join(w))(list(x))==''.join([x])for x,p,q in L)
 assert set(t[0].p for t in a).isdisjoint(set(p for x,p,q in L))
 st=[[p,q,h5(x)]for x,p,q in L]
 return Lang23(tr),L,h5(stable(st))
def prep23():
 expected=json.loads(C23_COUNTS)
 ans={}
 for e in FNS:
  model,X,stamp=X23(e)
  lens=[len(x)for x,p,q in X]
  assert stamp==expected[e][-1]
  assert [len(X),max(lens),sum(lens),sum(x-1 for x in lens)]==expected[e][2:6]
  assert sum(x*(x+1)//2 for x in lens)==expected[e][8]
  ans[e]=dict(layout=expected[e],seal=model.signature)
 return dict(bases=ans,toy=exams23())

C23_COUNTS="{\"IT\":[2593,17719,2100,114,79868,77768,13564,1999,1938700,\"e1e35ea895f1bc657ad53ed7a71f328cda7ee66227ea811e1a158e1736499d8a\"],\"RF\":[2750,17171,2227,118,78484,76257,13027,2068,1833741,\"322e55598f35020fe6017811545699788913a9c05723b4d41d607ae002ffd638\"],\"ZL\":[3369,15174,2803,82,69706,66903,10514,2309,1320768,\"9a2308849852d1dfcee4ec808ed8c66f6f92318309f50dd6cc8b4edc9c31a9e5\"]}\n"

def shaobj(o,h):
 h.update(stable(o).encode())
def rawbits(v):
 return ''.join('0'*(len(w)-1)+'1' for w in v)[:-1]
def try23(ed,pre,answers=False):
 model,X,stamp=X23(ed)
 assert pre['seal']==model.signature and stamp==pre['layout'][-1]
 hold={}
 if answers:
  golden=runs(ed)[1]
  assert len(golden)==len(X)
  for i,(s,p,q)in enumerate(X):
   row=golden[i]
   assert s==''.join(x.w for x in row)
   hold[i]=rawbits([x.w for x in row])
 else:
  # reproject from both arbitrary forced boundary patterns, without using the supplied counts
  for wd in ([list(s) for s,_,_ in X],[[s]for s,_,_ in X]):
   t=[''.join(a)for a in wd]
   assert t==[x for x,p,q in X]
   assert h5(stable([[p,q,h5(t[k])]for k,(x,p,q)in enumerate(X)]))==stamp
 H={m:{k:hashlib.sha256()for k in ['joint','marg','truth','prod']}for m in 'BFV'}
 syms={m:[]for m in H}
 def lnrat(A,Z):
  return math.log2(Z)-math.log2(A)
 for it,(x,p,q) in enumerate(X):
  comp=model.components(x)
  for m in H:
   arr,finish=model.layout(x,comp,m)
   pred,best,z,n,pm=solve23(arr,finish)
   assert best==model.direct(x,m,pred)
   shaobj([pred,str(best),str(z),n],H[m]['joint'])
   shaobj(list(map(str,pm)),H[m]['marg'])
   if answers:
    y=hold[it]
    yh=model.direct(x,m,y)
    assert len(y)==len(pm)and 0<yh<=best<=z
    H[m]['truth'].update((y+'\n').encode())
    H[m]['prod'].update((str(yh)+'\n').encode())
    tp=sum(a=='1' and b=='1' for a,b in zip(pred,y))
    fp=pred.count('1')-tp;fn=y.count('1')-tp
    sq=math.fsum(((u-(z if b=='1' else 0))/z)**2 for u,b in zip(pm,y))
    sq2=math.fsum((float(b)-u/z)**2 for u,b in zip(pm,y))
    assert abs(sq-sq2)<1e-11
    bit=lnrat(yh,z)
    assert abs(bit-math.log2(z/yh))<1e-9
    syms[m].append((p,q,y.count('1')!=0,[1,len(y),y.count('1'),bit,tp,fp,fn,int(y==pred),int(yh==best),int(n>1),sq]))
 sig={m:{k:h.hexdigest() for k,h in sd.items() if k in ['joint','marg']}for m,sd in H.items()}
 if not answers:return sig
 def summarise(h):
  G=defaultdict(list)
  qs=sorted({q for p,q,flag,r in h})
  for p,q,flag,r in h:
   G['ALL'].append(r)
   G['MULTIPLE' if flag else 'SINGLE'].append(r)
   G['P'+p].append(r)
   for q0 in qs:
    if q!=q0:G['X'+q0].append(r)
  def assemble(vs):
   x=[math.fsum(col) if j in (3,10)else sum(col)for j,col in enumerate(zip(*vs))]
   x.append(x[-1]/x[1]if x[1]else None)
   return x
  return {n:assemble(rs)for n,rs in G.items()}
 res={m:summarise(g) for m,g in syms.items()}
 for m in H:
  assert res[m]['ALL'][:3]==[pre['layout'][j]for j in (2,5,6)]
  assert res[m]['MULTIPLE'][0]==pre['layout'][7]
  assert res[m]['ALL'][2]==sum(res[m]['ALL'][j]for j in [4,6])
  sig[m].update({k:H[m][k].hexdigest()for k in ['truth','prod']})
 return dict(ed=ed,sig=sig,values=res)
def decide23(scores):
 out={}
 for other in 'BV':
  checks=[]
  for ed in FNS:
   f=scores[ed]['values']['F'];o=scores[ed]['values'][other]
   F=f['ALL'];B=o['ALL']
   if ed=='ZL':
    checks.extend([B[3]-F[3]>=8,all(f[k][3]<o[k][3]for k in f if k.startswith('X')),F[7]>B[7],F[5]+F[6]<B[5]+B[6],F[10]<B[10]])
   else:checks.append(F[3]<B[3])
  out[other]=checks
 out['pass']=all(all(v)for v in out.values())
 return out

def project(t):
 z=t['values']
 return dict(signatures=t['sig'],summary={mode:{key:y for key,y in v.items()if key in ('ALL','SINGLE','MULTIPLE')}for mode,v in z.items()},worst_omit={o:min(z[o][k][3]-z['F'][k][3]for k in z[o]if k.startswith('X'))for o in 'BV'})

def short(x):
 if isinstance(x,dict):return {k:short(v)for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [short(i)for i in x]
 if isinstance(x,float):return round(x,6)
 return x

pre=prep23()['bases']
forecast={ed:try23(ed,pre[ed],False)for ed in FNS}
data={ed:try23(ed,pre[ed],True)for ed in FNS}
for e in FNS:
 for m in 'BFV':
  for sig in ('joint','marg'):
   assert forecast[e][m][sig]==data[e]['sig'][m][sig]!=h5('')
print(json.dumps(short(dict(test='C23-S',editions={e:project(t)for e,t in data.items()},gates=decide23(data))),indent=2,sort_keys=True))

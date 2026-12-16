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


def split20(e):
 X=raw07(e)[0];train=[];test=[]
 for j,b in enumerate(X):
  if b.i<1 or b.i+1>=b.n:continue
  z=X[j-1:j+2]
  if any(m.c=='-' for m in z):continue
  assert len(set((m.f,m.loc,m.g)for m in z))==1
  (train if int(H[b.f]['B'])%2 else test).append(tuple(z))
 return train,test

import os, string, bisect
import decimal as dec
from functools import cache

def alttrios(X):
 d=defaultdict(list)
 for m in X:d[m.f,m.loc,m.g].append(m)
 s=[];q=[]
 for seg in d.values():
  for i,m in enumerate(seg):
   assert m.n==len(seg) and m.i==i
   if i==0 or i+1==len(seg):continue
   a,b=seg[i-1],seg[i+1]
   if not all(re.fullmatch('[a-z]+',j.w) for j in (a,m,b)):continue
   if int(m.p[1:])%2:s.append((a.w,m.w,b.w))
   elif i%2:q.append((m.k,a.k,b.k,a.w,b.w,m.p,m.q))
 return s,q
def layout(ed,answer=False):
 t,u=split20(ed)
 A=[(a.w,m.w,b.w)for a,m,b in t]
 Q=[(m.k,a.k,b.k,a.w,b.w,m.p,m.q)for a,m,b in u if m.i%2]
 positions={q[0]for q in Q}
 assert len(positions)==len(Q) and not any(q[i] in positions for q in Q for i in [1,2])
 assert not set(m.p for a,m,b in t)&set(m.p for a,m,b in u)
 X=raw07(ed)[0]
 for sub in ('a','cthschcphdaiinchy'):
  Y=[token(w.f,w.loc.split('.')[1],w.g,w.i,sub,int(w.k.split('.w')[-1])-1,w.n) if w.k in positions else w for w in X]
  assert all(m.k==n.k and (m.k in positions)==(n.w==sub and m.k in positions)for m,n in zip(X,Y))
  assert alttrios(Y)==(A,Q)
 T=None
 if answer:
  T=[m.w for a,m,b in u if m.i%2]
 return A,Q,T

import heapq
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
 def bestpair(self,k):
  j=k[-1];V=self.V
  if len(k)==1:
   best=(k,1,Fraction(1))
   return best,(('',0,Fraction())if k in V else best),(0,0,0,0,'0')
  h=[(Fraction(-1),k[0])]
  f=0;mxlen=0;cut=Fraction();killed=0
  best=[('',0,Fraction()),('',0,Fraction())]
  while h:
   m,pre=heapq.heappop(h)
   if -m<best[1][2]:
    cut=max(cut,-m);killed+=1+len(h);break
   f+=1;mxlen=max(mxlen,len(pre))
   den,p,ray=self.plane(('^'+pre)[-3:],j)
   n=-m.numerator;d=m.denominator*den
   w=pre+j;score=Fraction(n*p[0],d)
   for b in (0,1):
    if b and w in V:continue
    u,r,q=best[b]
    if score>q:best[b]=(w,1,score)
    if score==q:best[b]=(min(u,w),r+1,q)
   # raw mass of one child must be at least the best unknown seen;
   # future emissions all have mass <= 1. Keep equality.
   t=best[1][2];bot=t.denominator*n;target=(t.numerator*d+bot-1)//bot
   for ix,(mass,c)in enumerate(ray):
    if mass<target:
     cut=max(cut,Fraction(mass*n,d));killed+=26-ix;break
    heapq.heappush(h,(Fraction(-n*mass,d),pre+c))
  assert f*25+1==killed and cut<best[1][2]<=best[0][2] and best[1][0]not in V
  assert all(self.cond(u)==q for u,r,q in best)
  return best[0],best[1],(f,mxlen,killed,len(h),str(cut))
 def factor(self,side,mode,x):
  if not x:return dict.fromkeys(abc,1)
  key=side,mode,x
  if key not in self.factors:
   pot=(self.L,self.R)[side][mode,x];base=(self.I,self.E)[side]
   dts=[Fraction(1)+Fraction(pot[t]*(self.N+26),64*(base[t]+1))for t in abc]
   low=math.lcm(*(q.denominator for q in dts))
   v=[low//q.denominator*q.numerator for q in dts]
   g=math.gcd(*v);self.factors[key]={t:k//g for t,k in zip(abc,v)}
  return self.factors[key]
 def calc(self):
  K=defaultdict(Fraction)
  for w in self.V:K[edge(w)]+=self.cond(w)
  den=math.lcm(*(a.denominator for a in K.values()))
  self.DK=den
  self.NK=[den//K[k].denominator*K[k].numerator for k in KK]
  assert all((u==den if k in self.V and len(k)==1 else 0<=u<den) for u,k in zip(self.NK,KK))
  modes=[self.bestpair(k)for k in KK]
  self.ms=[u for u,v,c in modes];self.mu=[v for u,v,c in modes]
  book=[[k,h5(u[0]),u[1],str(u[2]),h5(v[0]),v[1],str(v[2]),str(K[k])] for k,(u,v,c) in zip(KK,modes)]
  rows=[c for u,v,c in modes]
  return dict(bestrows=h5(stable(book)),cut=h5(stable(rows)),expanded=sum(x[0]for x in rows),longest=max(x[1]for x in rows),maxexp=max(x[0]for x in rows),cut_paths=sum(x[2]for x in rows),unknown_den_digits=len(str(den)))
 def endpoints(self,mode,x,y):
  a=self.factor(0,mode,x);b=self.factor(1,mode,y)
  pots=[z*a[k[0]]*b[k[-1]] for k,z in zip(KK,self.bs)]
  return pots,sum(pots)
 def winner(self,W,den,arr):
  num=0;z=1;tag='';ties=0
  for w,(u,r,p) in zip(W,arr):
   c=w*p.numerator;d=p.denominator
   if c*z>num*d:num,z,tag,ties=c,d,u,r
   elif c*z==num*d:ties+=r;tag=min(tag,u)
  assert tag and ties
  return tag,ties,Fraction(num,z*den)
 def estimate(self,mode,x,y):
  key=mode,x,y
  if key not in self.entries:
   W,d=self.endpoints(*key)
   D=d*self.DK
   U=Fraction(D-sum(a*b for a,b in zip(W,self.NK)),D)
   assert 0<U<1
   v=self.winner(W,d,self.ms);u,r,p=self.winner(W,d,self.mu)
   uu=u,r,p/U
   assert p<=min(U,v[2]) and u not in self.V
   canon=[h5(v[0]),v[1],str(v[2].numerator),str(v[2].denominator),h5(u),r,str(uu[2].numerator),str(uu[2].denominator),str(U.numerator),str(U.denominator)]
   self.entries[key]=(W,d,v,uu,U,stable(canon)[:-1])
  return self.entries[key]
def input21(ed,truth=False):
 S,Q,T=layout(ed,truth);b=Body(S)
 checks=[len(S),len(b.V),len(Q),len(b.type),b.si,sum(len(t)-1 for a,t,c in S),len(b.states),len(b.J)]
 for i in (3,4):checks.append(len({hv(q[3],q[4])[i]for q in Q}))
 assert checks==dict(ZL=[9029,2275,4407,136,122,37595,911,3152,154,157],IT=[12644,2980,6246,156,187,51149,1084,3799,193,196],RF=[11855,2928,5947,161,249,48207,1103,3841,188,203])[ed]
 assert h5(stable(Q))==dict(ZL='b4c595c4ba379c26c6ce54fd9ce328bd161ca2ce6899366c0645b8ac2815d483',IT='5db4e0d2c5f1166ab194adb074f17fa5883f8fc16466a4b75e93b3695f172712',RF='e502452c6a8cbaef2c2e45a0c5e2a95d243cdf3a2d64040b4aae1339681758dc')[ed]
 data=dict(ed=ed,checks=checks,S=h5(stable(S)),Q=h5(stable(Q)),training=h5(stable([b.bs,sorted(b.hist.items()),sorted(b.L.items()),sorted(b.R.items())])))
 return b,Q,T,data
def aspa(p):return str(p.numerator),str(p.denominator)
def prediction21(ed,expected=None):
 b,Q,T,data=input21(ed,expected is not None)
 data['calc']=b.calc()
 sh=hashlib.sha256();sh.update(b'[')
 size=3;histo=[0]*6;hnew=[0]*6
 for i,row in enumerate(Q):
  parts=[]
  for j,(mode,pair)in enumerate(zip(MS,hv(row[3],row[4]))):
   W,d,v,u,U,rec=b.estimate(mode,*pair)
   histo[j]+=int(v[1]>1);hnew[j]+=int(u[1]>1)
   parts.append(rec)
  chunk=((',' if i else '')+'['+json.dumps(row[0])+',['+','.join(parts)+']]').encode('ascii')
  sh.update(chunk);size+=len(chunk)
 sh.update(b']\n')
 data.update(PRE=sh.hexdigest(),nbytes=size,entries=len(b.entries),tie_all=histo,tie_new=hnew)
 if expected is None:return data
 assert data==expected
 vr=[];truthrows=[]
 for row,t in zip(Q,T):
  known=int(t in b.V)
  k=Kidx[edge(t)]
  in0=b.cond(t)
  ps=[];up=[];hit=[];uhit=[];tie=[];utie=[];credit=[];ucredit=[]
  for j,(mode,pair)in enumerate(zip(MS,hv(row[3],row[4]))):
   W,d,v,u,U,rec=b.estimate(mode,*pair)
   val=Fraction(W[k],d)*in0
   assert val<=v[2] and(val!=v[2] or v[0]<=t)
   ps.append(val);hit.append(int(t==v[0]));tie.append(int(v[1]>1));credit.append(int(val==v[2]))
   if not known:
    val/=U
    assert val<=u[2]and(val!=u[2]or u[0]<=t)
    up.append(val);uhit.append(int(u[0]==t));utie.append(int(u[1]>1));ucredit.append(int(val==u[2]))
  truthrows.append([row[0],h5(t),known,[aspa(x)for x in ps]])
  vr.append((row[5],row[6],known,ps,hit,tie,credit,up,uhit,utie,ucredit))
 out=score21(vr)
 out.update(ed=ed,TRUTH=h5(stable(truthrows)),PRE=data['PRE'])
 return out

def score21(vr):
 D=dec.Decimal
 dec.getcontext().prec=60
 L=D(2).ln()
 @cache
 def pll(a):return (D(a.denominator)/D(a.numerator)).ln()/L
 stats={};results={}
 for branch in ('all','hint'):
  S=[]
  for row in vr:
   p,q,known=row[:3]
   h=branch=='hint'
   if h and known:continue
   vector,hits,ties,co=row[7:11]if h else row[3:7]
   dd=[pll(a)for a in vector];lf=[-math.log2(float(a))for a in vector]
   S.append((p,q,known,vector,hits,ties,co,dd,lf))
  group=defaultdict(list)
  qlist=sorted(set(t[1]for t in vr))
  for r in S:
   group[branch].append(r)
   if not h:group['seen' if r[2] else 'new'].append(r)
   group[branch+'.p:'+r[0]].append(r)
   for q in qlist:
    if q!=r[1]:group[branch+'.drop:'+q].append(r)
  tests={}
  for name,rows in group.items():
   hs=[];diff=[];bits=[];audit=[]
   for m in range(6):
    x=sum((r[7][m]for r in rows),D(0));b=math.fsum(r[8][m]for r in rows)
    assert abs(float(x)-b)<1e-8
    bits.append(x)
    hs.append([sum(r[4][m]for r in rows),sum(r[5][m]for r in rows),sum(r[6][m]for r in rows),round(b,12)])
   for mode in cmpr:
    j=MS.index(mode)
    d=bits[j]-bits[3]
    y=math.fsum(math.log2(float(r[3][3]/r[3][j])) for r in rows)
    assert abs(float(d)-y)<1e-8
    ch=[r[4][3]-r[4][j]for r in rows]
    assert sum(ch)==hs[3][0]-hs[j][0]
    diff.append([sum(ch),ch.count(1),ch.count(-1),round(y,12)])
    c0,c8=d>0,d>=8
    if (branch==name or '.drop:' in name)and min(abs(d),abs(d-8))<D('1e-30'):
     rs=math.prod((r[3][3]/r[3][j]for r in rows),start=Fraction(1))
     c0,c8=rs>1,rs>=256
    audit.append([c0,c8])
   results[name]=[len(rows),hs,diff]
   tests[name]=audit
  stats[branch]={k:[*tests[branch][j],results[branch][2][j][0],all(t[j][0]for n,t in tests.items() if n.startswith(branch+'.drop:')),min(results[n][2][j][3] for n in tests if n.startswith(branch+'.drop:'))]for j,k in enumerate(cmpr)}
  assert results[branch][0]==sum(z[0]for n,z in results.items()if n.startswith(branch+'.p:'))
 assert results['new'][0]==results['hint'][0] and results['all'][0]==results['new'][0]+results['seen'][0]
 return dict(tests=stats,rows=results)
def gate21(data):
 d={}
 for branch in ('all','hint'):
  t={}
  for k in cmpr:
   u=data['ZL']['tests'][branch][k]
   c=[data[ed]['tests'][branch][k]for ed in ('IT','RF')]
   checks=[u[1],u[2]>0,u[3],*[x for y in c for x in (y[0],y[2]>=0)]]
   t[k]=[all(checks),checks]
  t['contact']=all(t[k][0]for k in 'BFO');t['two-way']=all(t[k][0]for k in cmpr)
  d[branch]=t
 return d

def small(s):
 W=Body(s)
 # Independent recurrence by summing source events rather than using the histogram.
 def plane(r,j):
  p=[Fraction(1,27)]*27
  seq=[('^'+t[:i],t[-1],t[i] if i<len(t)-1 else '$')for a,t,b in s for i in range(1,len(t))]
  for length in range(0,min(3,len(r)+1)+1):
   h=('^'+r)[-length:] if length else ''
   for flag in (False,True):
    C=Counter(c for a,z,c in seq if a.endswith(h) and(not flag or z==j))
    p=[(16*q+C[c])/(16+sum(C.values()))for c,q in zip('$'+abc,p)]
  D,A,_=W.plane(('^'+r)[-3:],j)
  assert tuple(p)==tuple(Fraction(a,D)for a in A) and sum(p)==1
  return p
 def allnext(x,j):
  d,a,_=W.plane(('^'+x)[-3:],j)
  return [Fraction(y,d)for y in a]
 checks=0;ties=0
 for k in ('az','ab','aa','xy','pq'):
  j=k[1];i=k[0]
  ray=[(i,Fraction(1))]
  f={}
  for lev in range(3):
   rr=[]
   for x,prob in ray:
    p=plane(x,j) if len(x)<3 or x[1:] in ['yz','pq','aa'] else allnext(x,j)
    wf=x+j
    assert W.cond(wf)==prob*p[0]
    f[wf]=prob*p[0]
    rr.extend((x+c,prob*t)for c,t in zip(abc,p[1:]))
   ray=rr
  tail=max(z[1]for z in ray)
  assert sum(f.values())+sum(z[1]for z in ray)==1
  for u,winner in enumerate(W.bestpair(k)[:2]):
   w,pct,score=winner
   post={term:pr for term,pr in f.items()if not u or term not in W.V}
   assert tail<score and max(post.values())==score
   vv=sorted(v for v,r in post.items()if r==score)
   assert vv[0]==w and len(vv)==pct
   ties+=pct>1
   checks+=len(post)
 W.calc()
 for j,(mode,(a,b))in enumerate(zip(MS,hv('zxa','bbch'))):
  G,d,v,u,U,row=W.estimate(mode,a,b)
  assert Fraction(sum(G),d)==1
  assert sum(Fraction(G[Kidx[edge(t)]],d)*W.cond(t)for t in W.V)+U==1
  N=len(s);si=sum(1 for _,t,_ in s if len(t)==1)
  def wt(k):
   pi=Fraction(1+sum(t.startswith(k[0])for _,t,_ in s),N+26)
   qj=Fraction(1+sum(t.endswith(k[-1])for _,t,_ in s),N+26)
   p=Fraction(si+1,N+2)
   tc=sum(edge(t)==k for _,t,_ in s)
   b0=(tc+64*pi*(p if len(k)==1 else (1-p)*qj))/(N+64)
   l=sum(t.startswith(k[0])and a==hv(x,y)[j][0]for x,t,y in s) if a else 0
   r=sum(t.endswith(k[-1])and b==hv(x,y)[j][1]for x,t,y in s) if b else 0
   return b0*(1+l/(64*pi))*(1+r/(64*qj))
  PP=[wt(k)for k in KK];TT=sum(PP)
  assert all(Fraction(z,d)==p/TT for z,p in zip(G,PP))
 return checks,ties
def pre21():
 toys=[
  [('za','ab','bc'),('ra','ac','xx'),('rz','az','bb'),('ccc','a','g')],
  [('za','aaa','bc'),('qa','aba','bq'),('sh','zz','z'),('aa','x','aa'),('aaa','xy','bbb')],
  [('za','z','bc'),('za','b','ab')],
 ]
 st=[small(s)for s in toys]
 # By symmetry every new one-interior-letter completion of pair az ties.
 b=Body([('a',c+'z','b')for c in abc])
 v,u,r=b.bestpair('az')
 assert v[0]=='az' and u[1]==26 and u[0]=='aaz'
 dp=[input21(e)[3] for e in FNS]
 return dict(oracle=st,types6x=6*len(KK)*len(toys),tie_example=u[1],inputs=dp)

def project(z):
 return {"forecast_sha256":z["PRE"],"truth_sha256":z["TRUTH"],"overall":{n:r for n,r in z["rows"].items()if ":" not in n},"tests":z["tests"]}
def short(x):
 if isinstance(x,dict):return {k:short(v)for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [short(i)for i in x]
 if isinstance(x,float):return round(x,6)
 return x

def report(summary):
 return short(dict(test='C21-A',editions={e:project(t)for e,t in summary.items()},gates=gate21(summary)))

pre=pre21()
pred={e:prediction21(e)for e in FNS}
data={e:prediction21(e,expected=pred[e])for e in FNS}
print(json.dumps(report(data),sort_keys=True,indent=2,ensure_ascii=True))

"""Integer-valid multiplicity screens on stateless variable-expansion morphisms.
Floating-point solvers only *suggest* a dual witness. A self-contained verifier uses
the original streams and verifies exact integer inequalities for every cover."""
from streams import *
import numpy as np
import scipy as sp
from scipy.optimize import linprog
import gzip
from time import monotonic
K=12;W=6;E=8;BIN=4096;DEN=10**6
RS=(1,2,3,4,5,8,16,32,64,128,256,512,1024,2048,4096,8192)
QR=[(rule,r)for rule in ('floor','trim')for r in RS];Qn=len(QR)
AR=np.asarray(RS,dtype=np.int64)[:,None]
uk=lambda a:a.startswith('?')
def allweights(n):
 t=np.arange(n+1)[None,:]
 return np.concatenate((t//AR,np.maximum(0,t-AR)),axis=0)
def gt(x):return x.tolist() if type(x)==np.ndarray else x
def bins(n,floor,maximum):
 assert 0<floor<=maximum<=n
 for a in range(0,n-floor+1,BIN):
  b=min(a+BIN-1,n-floor)
  yield a,min(n,b+maximum)
def dump(name,data):
 b=encode(data)
 if '--check' in sys.argv:
  assert gzip.decompress((D/name).read_bytes())==b,name
 else:(D/name).write_bytes(gzip.compress(b,compresslevel=9,mtime=0))
 print(name,len(b),sha(b),flush=True)
class Ref:
 def __init__(self,t):
  self.n=len(t);self.ids=[]
  for k in range(1,K+1):
   ids={}
   self.ids.append(np.fromiter((ids.setdefault(t[i:i+k],len(ids))for i in range(len(t)-k+1)),dtype=np.int64))
  self.q=allweights(len(t))
 def stats(self,a=0,b=None):
  if b is None:b=self.n
  assert 0<=a<=b<=self.n
  mx=[];mass=[]
  for k,ids in enumerate(self.ids,1):
   r=np.bincount(np.bincount(ids[a:max(a,b-k+1)]))
   mx.append(max(0,len(r)-1));mass.append(self.q[:,:len(r)]@r)
  mx=np.array(mx);mass=np.array(mass).T
  assert np.all(mx[1:]<=mx[:-1]) and mass.shape==(Qn,K)
  return mx,mass
class Source:
 def __init__(self,t):
  self.t=t
  counts=Counter(t);self.g=sorted(a for a in counts if not uk(a));self.n=n=len(self.g)
  self.u=sum(f for a,f in counts.items() if uk(a));assert all(f==1 for a,f in counts.items()if uk(a))
  self.ind={a:i for i,a in enumerate(self.g)}
  self.obj=np.array([counts[a]for a in self.g]+[0]*n,dtype=np.int64)
  self.limits=np.array([E+1]*n+[E]*n)
  self.base=np.zeros((n+1,n*2),dtype=np.int64);self.base[:n,:n]=np.eye(n);self.base[:n,n:]=-np.eye(n);self.base[n,n:]=1
  self.dbase=np.array([1]*n+[E]);self.basekey=[('per',a)for a in self.g]+[('E',)]
  assert n>0
  repeat={}
  for w in range(1,K+1):
   ct=Counter(t[i:i+w]for i in range(len(t)-w+1))
   for s,f in ct.items():
    if f<2:continue
    assert not any(map(uk,s))
    key=tuple(sorted(s))
    if f>repeat.get(key,(0,))[0]:repeat[key]=f,s
  self.sr=list(repeat.values())
  self.rep=np.zeros((len(self.sr),n),dtype=np.int64)
  self.freq=np.fromiter((f for f,s in self.sr),dtype=np.int64)
  for i,(f,s)in enumerate(self.sr):
   for a in s:self.rep[i,self.ind[a]]+=1
  self.tr=[];self.tm=[];self.q=[];self.tk=[]
  q=allweights(len(t))
  for w in range(1,W+1):
   for o in range(w):
    c=Counter(t[i:i+w]for i in range(o,len(t)-w+1,w))
    c={s:f for s,f in c.items()if not any(map(uk,s))}
    if not c:continue
    z=max(c.values());cx=np.zeros((z+1,n),np.int64)
    for s,f in c.items():
     for a in s:cx[f,self.ind[a]]+=1
    A=q[:,:z+1]@cx;sumq=q[:,:z+1]@np.bincount(list(c.values()))
    assert np.all(A.sum(axis=1)==sumq*w)
    for j,b in enumerate(sumq):
     if b==0:continue
     self.tr.append(A[j]);self.tm.append(b);self.q.append(j);self.tk.append(('tile',w,o,*QR[j]))
  self.tr=np.asarray(self.tr);self.tm=np.asarray(self.tm);self.q=np.asarray(self.q)
 def constraints(self,stat):
  mx,mass=stat
  # Largest k (k=0 allowed) whose max target frequency >= f = first disallowing k minus 1.
  caps=np.searchsorted(-mx,-self.freq,side='right')
  ix=np.flatnonzero(caps<K)
  cap=caps[ix];ar=self.rep[ix]
  d=mass[self.q,:]+np.arange(K)[None,:]*self.tm[:,None]
  k=np.argmin(d,axis=1);amt=d.min(axis=1)
  A=np.zeros((len(ar)+len(amt)+self.n+1,2*self.n),dtype=np.int64)
  A[:self.n+1]=self.base;A[self.n+1:self.n+1+len(ar),:self.n]=ar;A[-len(amt):,:self.n]=self.tr
  b=np.concatenate((self.dbase,cap,amt))
  def key(i):
   if i<self.n+1:return self.basekey[i]
   i-=self.n+1
   if i<len(ar):
    f,s=self.sr[ix[i]];return ('rep',s,f,int(cap[i]+1))
   i-=len(ar);return (*self.tk[i],int(k[i]+1))
  return A,b,key
 def exact(self,stat,h):
  A,b,_=self.constraints(stat)
  l=[len(h[a])for a in self.g];x=l+[max(0,y-1)for y in l]
  assert all(len(h[a])<=4 for a in self.t if uk(a))
  assert self.obj@x<=sum(len(h[a])for a in self.t)<=self.obj@x+self.u*4
  assert np.all(A@x<=b),np.max(A@x-b)
 def solve(self,stat):
  A,b,key=self.constraints(stat)
  r=linprog(-self.obj,A_ub=A,b_ub=b,bounds=(0,None),method='highs-ds')
  assert r.success,r.message
  p=np.rint(np.maximum(-r.ineqlin.marginals,0)*DEN).astype(np.int64)
  nz=np.flatnonzero(p)
  # Pure Python integer arithmetic for final certification.
  target=[DEN*int(x)for x in self.obj];body=[];cost=0
  for i in nz:
   pi=int(p[i]);cost+=pi*int(b[i])
   body.append([pi,*key(i)])
   for j,z in enumerate(A[i]):target[j]-=pi*int(z)
  residual=sum(max(0,x)*int(y)for x,y in zip(target,self.limits,strict=True))
  return dict(bound=(cost+residual)//DEN+4*self.u,residual=residual,terms=body)
def alignment(src,h,target):
 # Source symbol lengths fixed; its spellings are hidden. All repeated instances must decode to the same exact substring.
 d=defaultdict(Counter);p=0
 for a in src:
  q=p+len(h[a])
  if not uk(a):d[a][target[p:q]]+=1
  p=q
 assert p==len(target)
 wrong=sum(sum(c.values())-max(c.values()) for c in d.values())
 return dict(inconsistent=wrong,conflictingSymbols=sum(len(c)>1 for c in d.values()))
def control_sources(ref):
 pat=(P/'PASINI.txt').read_text();u={'Pasini':crypt([st.ABC.index(c)+1 if c!='?'else 0 for c in pat if not c.isspace()])}
 for i,row in enumerate(st.ro(),1):u[f'R{i}']=crypt([c for r in row for c in r])
 for tag,t in ref.items():u[tag]=synthetic(t)[:2]
 def rep(c):return str(c)if c>0 else '?'+str(-c)
 return {tag:(tuple(map(rep,t)),{rep(c):h[c]for c in set(t)})for tag,(t,h)in u.items()}
def controls(ref,pr):
 rng=random.Random(141118);output={}
 for name,(t,h)in control_sources(ref).items():
  source=Source(t);pt=''.join(h[c]for c in t)
  alt=list(pt);rng.shuffle(alt);alt=''.join(alt)
  assert sig(alt)==pr['controls'][name]['shuffleHash']
  pair=dict(length=len(pt),m=len(t),U=source.u)
  for tag,v in (('true',pt),('shuffle',alt)):
   stat=Ref(v).stats();row=source.solve(stat)
   if tag=='true':source.exact(stat,h);assert row['bound']>=len(v)
   row['alignment']=alignment(t,h,v)
   if tag=='true':assert not row['alignment']['inconsistent']
   pair[tag]=row
  output[name]=pair
  print('control',name,len(pt),pair['true']['bound'],pair['shuffle']['bound'],pair['shuffle']['alignment'],flush=True)
 return output
def toy():
 words=[tuple(w)for n in range(1,6)for w in itertools.product('ab',repeat=n)]
 table=['','a','b','aa','ab','bb','aab']
 z=0;solves=0;rr={}
 for s in words:
  src=Source(s)
  for m,n in itertools.product(table,repeat=2):
   h={'a':m,'b':n};t=''.join(h[x]for x in s)
   if t not in rr:rr[t]=Ref(t).stats()
   stt=rr[t]
   src.exact(stt,h)
   if z%31==0:
    ans=src.solve(stt);assert ans['bound']>=len(t);solves+=1
   z+=1
 for t,h in [(tuple(['a','?1','b','a','?2','b']),{'a':'','b':'b','?1':'aabc','?2':''}),(tuple('aaaaa'),{'a':'abc'})]:
  pt=''.join(h[a] for a in t);src=Source(t);s=Ref(pt).stats()
  src.exact(s,h);assert src.solve(s)['bound']>=len(pt);solves+=1
 c=0
 for n in (4094,4095,4096,4097,4098,4111,8191,8192,8193,9501):
  for f in (1,2,13,54):
   for mx in (f,f+5,n//3,n-1,n):
    covers=list(bins(n,f,mx))
    for i in range(n-f+1):
     a,b=covers[i//BIN];assert a<=i and min(n,i+mx)<=b;c+=1
 return dict(binaryKeys=z,solves=solves,coverage=c)
def sources():
 x=json.loads((D/'sources.json').read_text())
 for key in sorted(x):
  if not key.endswith(':full'):continue
  info=x[key];s=trans(*key.split(':')[:3])[0]
  assert sig(s)==info['inputHash']
  yield key,Source(s)
def whole(ref,pr):
 out={};slist=dict(sources())
 for name,t in ref.items():
  tic=monotonic();rr=Ref(t);full=rr.stats();rec=out[name]={}
  for key,src in slist.items():
   L=(9*len(src.t)+9)//10;M=pr['data'][name][key]['maxBoth']
   result=rec[key]=dict(floor=L,maxBoth=M)
   if len(t)<L:result['status']='short';continue
   if M<L:result['status']='LZ';continue
   x=src.solve(full);result['whole']=x
   if x['bound']<L:result['status']='freq-whole';continue
   trials=[]
   for a,b in bins(len(t),L,M):
    stats=rr.stats(a,b);c=src.solve(stats)
    trials.append(dict(a=a,b=b,**c))
   result['covers']=trials
   hi=max(u['bound']for u in trials);result['maxCover']=hi
   result['status']='freq-cover' if hi<L else 'unresolved'
  print(name,len(t),round(monotonic()-tic,2),Counter(u['status']for u in rec.values()),
    [(k,y['status'],y.get('maxCover',y.get('whole',{}).get('bound',0)))for k,y in rec.items()if k.startswith('ZL:')],flush=True)
 return out
def main():
 pr=json.loads((D/'intervals.json').read_text())
 refs,files=corpus()
 chk=json.loads((D/'checks.json').read_text())
 for tag,t in refs.items():assert sig(t)==chk['controls'][tag]['inputHash']
 assert files==chk['viennaFiles']
 if '--controls'in sys.argv:
  out={'K':K,'W':W,'r':RS,'bin':BIN,'D':DEN,'E':E,'toy':toy(),'controls':controls(refs,pr)}
  print(out['toy']);saved('factor-checks.json',out)
 else:
  assert (D/'factor-checks.json').is_file()
  for line in (D/'FLOCK.sha256').read_text().splitlines():
   dg,path=line.split();assert sha((D/path).read_bytes())==dg
  out=whole(refs,pr);dump('factors.gz',out)
if __name__=='__main__':main()

"""C43-H: alias recovery under fixed Latin pair scores; read-only, offline."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 4:
    raise SystemExit('replay.py INPUTS MACER_JSON ALCORPUS_ZIP')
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

def load22():
    path = Path(sys.argv[3])
    assert h5(path.read_bytes()) == '6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
    with zipfile.ZipFile(path) as ip:
        root = xml.fromstring(ip.read('alcorpus_0.4.0/Avic_Canon_la.xml'))
    name = lambda r: r.tag.rsplit('}', 1)[-1]

    def walk(b):
        tag = name(b)
        if tag in ('note', 'sic'):
            return ''
        if tag == 'lb':
            return '\uffff' if b.get('break') == 'no' else ' '
        if tag == 'choice':
            return walk(next((t for t in b if name(t) == 'corr')))
        body = (b.text or '') + ''.join((walk(t) + (t.tail or '') for t in b))
        return ' ' + body + ' ' if tag in ('p', 'head') else body
    lats = [re.findall('[^\\W\\d_]+', ud.normalize('NFKC', re.sub('\\s*\\uffff\\s*', '', walk(r))).casefold()) for r in root.iter() if name(r) == 'div' and r.get('type') == 'liber']
    assert len(lats) == 5 and sum(map(len, lats)) == 960420
    return lats

def mac22():
    b = Path(sys.argv[2]).read_bytes()
    assert h5(b) == '652b9ad8e415a1341b68cc40299c9f1eb881cb9894320a8801de7b726fcea2b6'
    ct = [re.findall('[a-z]+', ''.join((c for c in ud.normalize('NFD', u['text'].split('About this digital edition')[0].lower()) if not ud.combining(c))).replace('v', 'u').replace('j', 'i')) for u in json.loads(b)['chapters']]
    assert h5(stable([''.join(t) for t in ct])) == 'b19fd46fc3c29eacd9aa444d280bcac1ebc2aafdddfdf6196d5a88c575ace81e'
    return ct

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
def nor38(s):
 z=''.join(c for c in ud.normalize('NFKD',s)if not ud.combining(c)).replace('v','u').replace('j','i').replace('æ','ae').replace('œ','oe')
 if re.fullmatch('[a-z]+',z):return z
 return None
import itertools
from fractions import Fraction
from functools import lru_cache
import numpy as np
L38='abcdefghiklmnopqrstuwxyz'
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
def make38():
 m=mac22();a=load22()
 assert h5(stable(m))=='5e8520094184b1effbdfcb99eae53f70da26dc7f3a61c952980fd178de9ee86d'
 assert h5(stable(a))=='c07e55b0895a81ee6d3a66544b2573957b528bd6fa37718abdc15721a42e4bc8'
 a=[[nor38(t)for t in z]for z in a]
 assert h5(stable(a))=='e8a9f6cb93d616bb049025c5c4c571250c3af1b85470174688eb650ecac75021'
 L=set(L38);assert all(set(t)<=L for z in m+a for t in z if t)
 N=mat38((w for z in a[:3]for w in z if w),L38)
 S=latin38(N)
 return m,a,N,S
def targets38(m,a):
 C={c:chr(97+(7*i+3)%24) for i,c in enumerate(L38)}
 encrypt=lambda t:tuple(C[x]for x in t)
 for k,u in [('M',[(j%2,encrypt(w)) for j,x in enumerate(m)for w in x]),('A5',[(i//256%2,encrypt(w))for i,w in enumerate(a[4])if w])]:
  yield k,[y for i,y in u if i==0],[y for i,y in u if i==1]
 for e in FNS:
  u=[(int(H[p.split('.')[0]]['B'])%2,w)for b in src22(e,True)for p,w in b]
  assert len(u)=={'ZL':28491,'IT':33383,'RF':32425}[e]
  for d in 'RGP':
   T=[substr38(w,d)for i,w in u if i]
   Y=[substr38(w,d)for i,w in u if not i]
   yield e+d+'+',T,Y
   yield e+d+'-',[w[::-1]for w in T],[w[::-1]for w in Y]
def extract38(T,Y):
 f=Counter(x for w in T for x in w)
 K=sorted(f,key=lambda c:(-f[c],c))[:10]
 assert len(K)==len(set(K))==10
 X=mat38(T,K)
 Z=sorted(set(Y)-set(T))
 S=set(K);h=[w for w in Z if len(w)>=3 and set(w)<=S]
 result=[len(T),len(Y),len(Z),len(h),h5(stable(T)),h5(stable(Y)),h5(stable(K)),h5(stable(X)),sum(sum(x)for x in X)]
 return K,X,h,result
def pre38(m,a,N,S):
 return {'recipe':[h5(stable(N)),h5(stable(S))],'inputs':{k:extract38(T,Y)[3]for k,T,Y in targets38(m,a)}}
def direct38(X,S,t):
 k=len(t)
 u=(0,)+tuple(i+1 for i in t);v=tuple(t)+(len(S)-1,)
 return sum(c*S[u[i]][v[j]]for i,row in enumerate(X)for j,c in enumerate(row))
def fields43(X,S,order,cycles=22):
 k,q=len(X)-1,len(S)-1
 assert k>=1 and q>=1 and X[0][k]==0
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
   P[ia,ja]=mat
 # Dual decomposition: preserve the exact score of every assignment, including aliases.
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
 return V,J
def order38(X):
 k=len(X)-1
 def pair(i,j):return X[i+1][j]+X[j+1][i]
 o=[]
 while len(o)<k:
  def score(i):return 2*sum(pair(i,j)for j in o)+sum(pair(i,j) for j in range(k) if i!=j)+X[i+1][i]+X[0][i]+X[i+1][k]
  o.append(max((i for i in range(k)if i not in o),key=lambda i:(score(i),-i)))
 return o

def split43(seq,ab):
 t={x:i for i,x in enumerate(ab)};counter=[0,0]
 def glyph(x):
  if x not in t:return x
  i=t[x];counter[i]+=1
  return 'yz'[i] if counter[i]%2==0 else x
 return [tuple(glyph(x)for x in w)for w in seq]
def targets43(m,a):
 for e,T,Y in targets38(m,a):
  if e in ('M','A5'):
   true={chr(97+(7*i+3)%24):c for i,c in enumerate(L38)}
   yield e,T,Y,true,()
   f=Counter(x for w in T for x in w)
   ab=sorted(f,key=lambda x:(-f[x],x))[:2]
   rev={**true,'y':true[ab[0]],'z':true[ab[1]]}
   assert not set('yz')&set(true)
   yield e+'H',split43(T,ab),split43(Y,ab),rev,tuple(ab)+('y','z')
  else:yield e,T,Y,None,()
def material43():
 m,a,N,S=make38()
 assert h5(stable(pre38(m,a,N,S)))=='3493247177342de7524f6feccec2b407e2764271826a9ab0ac0cec90afa7f382'
 inputs={'language':[h5(stable(n))for n in (N,S)],'rows':{}}
 jobs={};refs={}
 for e,T,Y,truth,ab in targets43(m,a):
  K,X,h,b=extract38(T,Y)
  f=Counter(x for w in T for x in w)
  ns=[f[x] for x in K]
  inputs['rows'][e]=b+[h5(stable(ns)),h5(stable(h)),len(set(K)&set(ab))if ab else None]
  jobs[e]=X,ns
  refs[e]=(K,h,truth,ab)
 assert len(jobs)==22
 return inputs,(S,jobs),(a[3],refs)
@lru_cache(maxsize=4)
def f43(n):
 # Exact floor of 128*log2 r using integer powers; no floating-point rounding.
 return np.cumsum([0]+[(r**128).bit_length()-1 for r in range(1,n+1)],dtype=np.int64)
def direct43(X,S,ns,t,F):
 d=Counter()
 for i,v in enumerate(t):d[v]+=ns[i]
 p=sum(int(F[v])for v in d.values())-sum(int(F[v])for v in ns)
 z=direct38(X,S,t)
 assert p>=0
 return [z-p,z,p,len(d)]
def charges43(count,F):
 # c is total multiplicity already committed to one output letter.
 # P(c,n)=F(c+n)-F(c)-F(n); P(c+t,n)-P(c,n)>=0 by convexity of F.
 # Precompute that difference for every possible prefix subset, and later n.
 sums=[0];out=[]
 for j,t in enumerate(count):
  p=np.array(sums,dtype=np.int64)[:,None]
  n=np.array(count[j+1:],dtype=np.int64)[None,:]
  delta=F[p+t+n]-F[p+t]-F[p+n]+F[p]
  assert delta.min(initial=0)>=0
  out.append(delta)
  sums+=[x+t for x in sums]
 return out
def solve43(X,S,ns,audit=False):
 k=len(X)-1;q=len(S)-1
 assert k==len(ns)>0 and q and min(ns)>=0
 order=order38(X)
 inv=tuple(order.index(j)for j in range(k))
 V,J=fields43(X,S,order)
 F=f43(sum(ns))
 cost=charges43([ns[i]for i in order],F)
 state=np.zeros(q,dtype=np.int64)
 grid=np.arange(q)
 assert max(max(map(abs,c))for c in S)*sum(map(sum,X))<10**10
 assert F[-1]<10**11 and k<=10
 nodes=0;best=None;ties=[]
 def visit(pref,d,R,g):
  nonlocal nodes,best,ties
  nodes+=1
  if d==k-1:
   bound=int(R[0].max())+g
   if best is None or bound>best:best=bound;ties=[]
   if bound==best:
    for a in np.flatnonzero(R[0]==bound-g):
     sol=pref+(int(a),)
     z=tuple(sol[i]for i in inv)
     assert direct43(X,S,ns,z,F)[0]==bound
     ties.append(z)
   return
  # Each child changes the future penalties only on its chosen output.
  rows=J[d]+R[None,1:,:]
  rows[grid,:,grid]-=cost[d][state]
  gains=R[0]+g
  upper=rows.max(axis=2).sum(axis=1)+gains
  if audit:
   for tail in itertools.product(range(q),repeat=k-d):
    seq=pref+tail
    z=tuple(seq[i]for i in inv)
    assert direct43(X,S,ns,z,F)[0]<=int(upper[tail[0]])
  for a in (-upper).argsort():
   if best is not None and upper[a]<best:break
   state[a]|=1<<d
   visit(pref+(int(a),),d+1,rows[a],int(gains[a]))
   state[a]^=1<<d
 visit((),0,V,0)
 assert best is not None and ties and len(ties)==len(set(ties)) and not state.any()
 return best,sorted(ties),nodes
def train43(data,echo=False):
 S,jobs=data
 pack={};keys={};work={}
 for e,(X,ns)in jobs.items():
  best,ties,n=solve43(X,S,ns)
  codes=[''.join(L38[i]for i in t)for t in ties]
  assert codes==sorted(codes)
  metrics=[direct43(X,S,ns,t,f43(sum(ns)))for t in ties]
  pack[e]=[best,len(codes),h5(stable(codes)),h5(stable(metrics)),[min(c)for c in zip(*metrics)],[max(c)for c in zip(*metrics)]]
  keys[e]=codes;work[e]=n
  if echo:print(stable([e,pack[e],n]),end='',flush=True)
 return pack,keys,work
def ord38():
 return [sorted(range(10),key=lambda i:(h5('C38L|'+str(r)+'|'+str(i)),i))for r in range(1,4096)]
def operate38(V,words,t,pp):
 app=bytes(range(len(t)))
 def evaluate(y):
  tab=bytes.maketrans(app,y)
  return sum(z.translate(tab) in V for z in words)
 obs=evaluate(t);rep=[evaluate(bytes(t[i]for i in p))for p in pp]
 return [obs,sum(rep),sum(z==obs for z in rep),sum(z>=obs for z in rep),h5(stable(rep))]
def apply38(V,K,ties,pp,h,truth=None):
 w=[bytes(K.index(y)for y in z)for z in h]
 rows=[]
 for t in ties:
  assert len(t)==len(K)
  out=operate38(V,w,t.encode('ascii'),pp)
  if truth is None:out.extend((None,None))
  else:
   same=[truth[y]==x for y,x in zip(K,t)]
   out.extend((sum(same),sum(all(same[i]for i in z)for z in w)))
  rows.append(out)
 return rows

def hold43(data,keys):
 source,refs=data
 V={w.encode('ascii')for w in source if w}
 assert len(V)==18405
 pp=ord38()
 results={};margins={};gate={}
 for e,(K,h,truth,ab)in refs.items():
  ties=keys[e]
  rows=apply38(V,K,ties,pp,h,truth)
  c=len(h)
  distinct=[];special=[]
  for t,row in zip(ties,rows):
   f=dict(zip(K,t))
   decode=[''.join(f[x]for x in w).encode('ascii') for w in h]
   matched=[w for w in decode if w in V]
   assert len(matched)==row[0]
   distinct.append(len(set(matched)))
   if ab:special.append(sum(1 for x in ab if f.get(x)==truth[x]))
  lo=[min(x)if x[0]is not None else None for x in zip(*[z[:4]+z[5:]for z in rows])]
  hi=[max(x)if x[0]is not None else None for x in zip(*[z[:4]+z[5:]for z in rows])]
  g=[c>=50,min(distinct)*20>=3*c,(hi[3]+1)*200<=4096]
  if truth:g.extend([lo[4]>=8,lo[5]*2>=c])
  if ab:g.extend([len(set(ab)&set(K))==4,min(special)==4])
  results[e]=dict(h=c,n=len(rows),lo=lo,hi=hi,sig=h5(stable(rows)),gates=g,types=[min(distinct),max(distinct),h5(stable(distinct))],special=[min(special),max(special),h5(stable(special))]if ab else None)
 calibration=all(all(results[e]['gates'])for e in ('M','A5','MH','A5H'))
 for mode,sign in itertools.product('RGP','+-'):
  v=mode+sign
  names=[e+v for e in FNS]
  same=[]
  for x,y in itertools.combinations(names,2):
   K,W=refs[x][0],keys[x]
   J,B=refs[y][0],keys[y]
   P=[(i,J.index(g))for i,g in enumerate(K)if g in J]
   mn=min(sum(t[i]==u[j]for i,j in P)for t in W for u in B)
   same.append([len(P),mn])
  margins[v]=same
  gate[v]=calibration and all(all(results[e]['gates'])for e in names)and all(u>=8 and n>=8 for u,n in same)
 return dict(table=results,compare=margins,control=calibration,gates=gate,perms=h5(stable(pp)),A4types=len(V))
def toy43():
 import random
 assert [int(t)for t in f43(4)]==[0,0,128,330,586]
 assert split43(['abcaba','abba','a'],('a','b'))==[tuple('abcyza'),tuple('ybza'),tuple('y')]
 assert split43(['ab'],('a','b'))==[tuple('ab')]
 assert all(f43(16)[1:]>=0)
 for r in range(11):assert f43(1024)[2**r]-f43(1024)[2**r-1]==128*r
 cases=[];tested=0
 for q,k,seed in itertools.product(range(1,6),range(1,6),range(4)):
  rd=random.Random(100*q+10*k+seed)
  X=[[rd.randrange(10*seed+1)for _ in range(k+1)]for _ in range(k+1)]
  X[0][-1]=0
  S=[[-rd.randrange(500*seed+1)for _ in range(q+1)]for _ in range(q+1)]
  ns=[rd.randrange(1,31)for _ in range(k)]
  best,ties,n=solve43(X,S,ns,audit=seed>0)
  # Separate scalar enumeration, all ordered assignments (not permutations).
  F=[0]
  for z in range(1,sum(ns)+1):F.append(F[-1]+(z**128).bit_length()-1)
  tab={}
  for t in itertools.product(range(q),repeat=k):
   u=[sum(ns[i]for i,c in enumerate(t)if c==j)for j in range(q)]
   a=sum(F[i]for i in u)-sum(F[i]for i in ns)
   assert (a==0)==(len(set(t))==k)
   cost=sum(X[i][j]*S[0 if i==0 else 1+t[i-1]][q if j==k else t[j]]for i in range(k+1)for j in range(k+1))
   tab[t]=cost-a;tested+=1
  assert best==max(tab.values()) and ties==[t for t in tab if tab[t]==best]
  cases.append([q,k,seed,best,len(ties)])
 # Unique homophonic optimum.
 mat=[[1,1,0],[0,0,1],[0,0,1]]
 S=[[0,-512,-1],[-1,-1,0],[-1,-1,-512]]
 best,ties,n=solve43(mat,S,[1,1],audit=True)
 assert best==-128 and ties==[(0,0)]
 rows=apply38({b'aaa'},'xy',['aa'],[[0,1],[1,0]],['xyx','yxy'],dict(x='a',y='a'))
 assert rows[0][:4]==[2,4,2,2] and rows[0][5:]==[2,2]
 return [tested,len(cases),h5(stable(cases)),best,rows]

if __name__=='__main__':
 assert h5(stable(toy43()))=='2822e1463574c8e333251234dbbfc3f934974dcca9eacaf27a7c05307ab6d47c'
 meta,fit,hold=material43()
 assert h5(stable(meta))=='c57d70ae2983e05975dbaccdcf9118da65b3ce6f9296665b8471e51f57b39f22'
 first,discard,_=train43(fit)
 del discard
 assert h5(stable(first))=='04c8b2792b54f5f7a4d067f8fb0f6a8f333150c3b41332b581dd27f51f932c06'
 model,keys,_=train43(fit)
 assert model==first
 result=hold43(hold,keys)
 assert h5(stable(result))=='789bfcf20814047fa064056b4b162e5f85525ec1a32f83afb36f5159d95026bc'
 print(stable(model),end='')
 print(stable(result),end='')

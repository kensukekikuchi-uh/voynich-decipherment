"""Letter decipherment control and held-out lexical reachability; read-only, offline."""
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
def training38(m,a,S):
 rt={};keys={}
 for e,T,Y in targets38(m,a):
  K,X,h,b=extract38(T,Y)
  assert max(max(map(abs,c))for c in S)*b[-1]<10**10 and len(K)==10
  best,ties,n=solve38(X,S)
  strings=[''.join(L38[i]for i in t)for t in ties]
  assert strings==sorted(strings)
  rt[e]=[best,len(ties),h5(stable(strings)),n]
  keys[e]=(K,strings)
 return rt,keys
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
  assert len(t)==len(K)==len(set(t))
  out=operate38(V,w,t.encode('ascii'),pp)
  if truth is None:out.extend((None,None))
  else:
   same=[truth[y]==x for y,x in zip(K,t)]
   out.extend((sum(same),sum(all(same[i]for i in z)for z in w)))
  rows.append(out)
 return rows
def hold38(m,a,keys):
 pp=ord38()
 V={w.encode('ascii')for w in a[3]if w}
 truth={chr(97+(7*i+3)%24):c for i,c in enumerate(L38)}
 results={};margins={};gate={}
 for e,T,Y in targets38(m,a):
  K,X,h,b=extract38(T,Y)
  kh,ties=keys[e]
  assert K==kh
  control=e in ('M','A5')
  rows=apply38(V,K,ties,pp,h,truth if control else None)
  c=len(h)
  lo=[min(x)if x[0]!=None else None for x in zip(*[z[:4]+z[5:]for z in rows])]
  hi=[max(x)if x[0]!=None else None for x in zip(*[z[:4]+z[5:]for z in rows])]
  gates=[c>=50,lo[0]*100>=c*15,(hi[3]+1)*200<=4096]
  if control:gates.extend([lo[-2]>=8,lo[-1]*2>=c])
  results[e]=dict(h=c,n=len(rows),lo=lo,hi=hi,sig=h5(stable(rows)),gates=gates)
 calibration=all(all(results[e]['gates'])for e in ('A5','M'))
 for mode,sign in itertools.product('RGP','+-'):
  v=mode+sign
  names=[e+v for e in FNS]
  same=[]
  for x,y in itertools.combinations(names,2):
   K,W=keys[x];J,B=keys[y]
   P=[(i,J.index(g))for i,g in enumerate(K)if g in J]
   mn=min(sum(t[i]==u[j]for i,j in P)for t in W for u in B)
   same.append([len(P),mn])
  margins[v]=same
  gate[v]=calibration and all(all(results[e]['gates'])for e in names)and all(u>=8 and n>=8 for u,n in same)
 return dict(table=results,compare=margins,control=calibration,gates=gate,perms=h5(stable(pp)),A4types=len(V))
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
 assert substr38('kshee','G')==('k','sh','e','e')
 assert substr38('kshee','R')==tuple('kshee')
 T=[tuple('abbccccc'),tuple('abc')]
 V=mat38(T,'abc')
 S=latin38(V)
 X=mat38(T,'cab')
 score,ties,n=solve38(X,S);assert (2,0,1) in ties
 K,X,h,z=extract38([tuple('abcdefghija')],[tuple(t)for t in ['abcdefghija','abc','ab','aac','abc','klm','zxy']])
 assert h==[tuple('aac'),tuple('abc')] and z[:4]==[1,7,5,2]
 pp=[list(range(10)),list(range(9,-1,-1))]
 Q=apply38({b'aac',b'abc'},K,['abcdefghij'],pp,h,{c:c for c in K})
 assert Q[0][:4]==[2,2,1,1] and Q[0][-2:]==[10,2]
 return [len(outcomes),nvisited,h5(stable(outcomes)),score,len(ties),Q]

def pre39(m,a,N,S):
 old=pre38(m,a,N,S)
 assert h5(stable(old))=='3493247177342de7524f6feccec2b407e2764271826a9ab0ac0cec90afa7f382'
 V=sorted(set(t for t in a[3]if t))
 assert len(V)==18405
 C={}
 for e,T,Y in targets38(m,a):
  K,X,h,b=extract38(T,Y)
  assert b==old['inputs'][e] and len(set(h))==len(h)
  C[e]=[h5(stable(K)),h5(stable(h)),len(h),(3*len(h)+19)//20]
 return [h5(stable(V)),C]
def shape39(w):
 d={}
 return tuple(d.setdefault(x,len(d))for x in w)
def domains39(V,A):
 assert V==sorted(set(V)) and len(A)==len(set(A))
 D=defaultdict(list)
 for j,v in enumerate(V):
  assert v and set(v)<=set(A)
  D[shape39(v)].append(j)
 return D
def projection39(V,A,K,h,dom):
 # The same sequence of first-occurrence labels iff there is a local injection.
 assert len(K)==len(set(K))<=len(A) and len(h)==len(set(h))
 assert all(w and set(w)<=set(K)for w in h)
 lists=[dom.get(shape39(w),[])for w in h]
 total=sum(1 for d in lists if d)
 f=Counter(x for w,d in zip(h,lists) if d for x in set(w))
 order=sorted(K,key=lambda x:(-f[x],K.index(x)))
 B=max(1,len(h).bit_length())
 n=len(A);g=max(1,(n-1).bit_length())
 base=(1<<B)-1
 axes=[1<<(i*B)for i in range(n)]
 # One packed integer per partial projection. Subtraction with no borrowing
 # simultaneously tests all n possible extensions, one lane per target.
 allaxes=sum(axes)
 letters=[tuple(A.index(c)for c in v)for v in V]
 mper=(1<<g)-1
 tabs=[defaultdict(dict)for _ in order]
 masks=0
 for w,d in zip(h,lists):
  if not d:continue
  keyparts=[(i,w.index(x))for i,x in enumerate(order)if x in w]
  # Build the trie of partial keys required by this one source word only.
  slice_=[{}for _ in keyparts]
  for rid in d:
   v=letters[rid];r=0
   for (i,p),l in zip(keyparts,slice_):
    z=v[p]
    l[r]=l.get(r,0)|axes[z]
    r|=z<<(i*g)
  # Charge one lost point exactly when the most recent relevant letter
  # rules out all still-compatible target words. No assignments of letters
  # absent from this source word are needed for this necessary condition.
  mask=0
  for (i,p),l in zip(keyparts,slice_):
   D=tabs[i][mask]
   for r,z in l.items():
    D[r]=D.get(r,0)+(allaxes-z)
   mask|=mper<<(i*g)
   masks+=len(l)
 rect=[[(s,t)for s,t in x.items()]for x in tabs]
 return (total,order,rect,B,g,allaxes),lists,masks
def search39(A,proj,need):
 total,order,rect,B,g,allaxes=proj
 n,m=len(A),len(order)
 assert need>=0
 lane=(1<<B)-1
 left=[math.perm(n-j,m-j)for j in range(m+1)]
 count=[0]*(m+1)
 cuts=[0]*(m+1)
 def visit(key,depth,free,up):
  count[depth]+=1
  if up<need:
   cuts[depth]+=1
   return None
  if depth==m:
   return {x:A[(key>>(g*i))&((1<<g)-1)] for i,x in enumerate(order)},up
  packed=up*allaxes
  for mask,D in rect[depth]:
   packed-=D.get(mask&key,0)
  assert packed>=0
  available=free
  while free:
   j=free&-free;free^=j;j=j.bit_length()-1
   child=(packed>>(B*j))&lane
   assert child<=up
   if child<need:
    count[depth+1]+=1;cuts[depth+1]+=1
    continue
   witness=visit(key|(j<<(g*depth)),depth+1,available^(1<<j),child)
   if witness is not None:return witness
  return None
 witness=visit(0,0,(1<<n)-1,total)
 covered=sum(a*b for a,b in zip(cuts,left))
 assert covered<=left[0] and (witness is None)==(covered==left[0])
 if witness is None:
  for i in range(m):assert (count[i]-cuts[i])*(n-i)==count[i+1]
 return witness,covered,count,cuts
def score39(h,ks,V):
 return sum(''.join(ks[c] for c in w)in V for w in h)
def solve39(V,A,K,h,need,dom,known=None):
 D=[dom.get(shape39(w),[])for w in h]
 if known is None:
  p,L,masks=projection39(V,A,K,h,dom)
  assert D==L
  res,covered,t,n=search39(A,p,need)
 else:
  val=score39(h,known,set(V))
  assert val>=need
  res,covered,t,n,masks=(known,val),0,[],[],0
 ys=None
 if res is not None:
  k,points=res
  assert len(set(k.values()))==len(K)==len(k) and set(k)==set(K) and set(k.values())<=set(A)
  assert points==score39(h,k,set(V)) and points>=need
  ys=[points,h5(stable(''.join(k[q]for q in K)))]
 sig=h5(stable(D))
 return [len(h),need,sum(bool(d)for d in D),sum(map(len,D)),sig,int(res is not None),ys,covered,t,n,masks]
def run39(m,a,echo=False):
 V=sorted(set(t for t in a[3]if t))
 A=L38;dom=domains39(V,A)
 C={chr(97+(7*i+3)%24):c for i,c in enumerate(A)}
 ans={}
 for e,T,Y in targets38(m,a):
  K,X,h,b=extract38(T,Y)
  known={q:C[q]for q in K}if e in ('M','A5')else None
  ans[e]=solve39(V,A,K,h,(3*len(h)+19)//20,dom,known)
  if echo:print(stable([e,ans[e]]),end='',flush=True)
 assert len(ans)==20
 gates={q+s:all(ans[k][5]for k in ['M','A5']+[e+q+s for e in FNS])for q in 'RGP'for s in '+-'}
 return [ans,gates]

def toy39():
 import random
 r=random.Random(838191)
 cases=[('abcde','0123',['0101','1001','0110','1122'],['abab','baab','abba','aabb']),
        ('abc','012',['010','101','110','222'],['aba','bab','bba']),
        ('abc','01',['010'],[]),('abc','01',[],[]),('abcde','0123',['000'],['bbb','aaa','eee']),
        ('abcde','0123',['01201','210','02','022','111','303'],['cabca','bac','aab','cee','bbb','ece','eae'])]
 for _ in range(98):
  A='abcdef'[:r.randint(2,6)];K='0123'[:r.randint(1,min(4,len(A)))]
  t=dict(zip(K,r.sample(A,len(K))))
  gen=lambda x:''.join(r.choice(x)for _ in range(r.randint(1,6)))
  W=[gen(K)for _ in range(r.randint(1,12))]
  V=[gen(A)for _ in range(r.randint(0,20))]
  V+=[''.join(t[x]for x in w)for w in W if r.randint(0,2)==0]
  cases.append((A,K,W,V))
 receipts=[];visited=0;projections=0
 for A,K,W,V in cases:
  V=sorted(set(V));D=domains39(V,A)
  for orient in (1,-1):
   h=sorted(set(w[::orient]for w in W))
   P,L,masks=projection39(V,A,K,h,D)
   # Direct enumeration, including all unused symbols and all partial keys.
   inv={x:j for j,x in enumerate(V)}
   exhaustive=[set()for w in h];best=-1
   for key in itertools.permutations(A,len(K)):
    k=dict(zip(K,key));hit=0
    for i,w in enumerate(h):
     x=''.join(k[c] for c in w)
     if x in inv:
      hit+=1;exhaustive[i].add(inv[x])
    best=max(hit,best);visited+=1
   assert L==[sorted(u)for u in exhaustive]
   total,order,rect,B,g,units=P
   for depth in range(len(K)):
    for key in itertools.permutations(A,depth):
     ks=dict(zip(order,key))
     possible=lambda w,v:all(ks.get(q,y)==y for q,y in zip(w,v))
     got=sum(any(possible(w,V[j])for j in d)for w,d in zip(h,L))
     prefix=sum(A.index(y)<<(g*i)for i,y in enumerate(key))
     packed=got*units-sum(t.get(prefix&s,0)for s,t in rect[depth])
     for j,y in enumerate(A):
      if y in key:continue
      ks[order[depth]]=y
      want=sum(any(possible(w,V[t])for t in d) for w,d in zip(h,L))
      assert (packed>>(B*j))&((1<<B)-1)==want
      projections+=1
   for need in sorted({0,best,best+1,(3*len(h)+19)//20}):
    res=solve39(V,A,K,h,need,D)
    assert res[5]==int(best>=need)
    receipts.append([len(A),len(K),len(h),need,best,res])
 return [len(receipts),visited,projections,h5(stable(receipts))]

if __name__=='__main__':
 assert h5(stable(toy38()))=='e4d40f4f75741ab5b298bf078c28eaa796e2aef174d42e8109448364a60ab854'
 assert h5(stable(toy39()))=='c8154be8c3b0ca3628a45cccf74aa79fec509d3efa1fcf7198a6c3058dd6dcd9'
 m,a,N,S=make38()
 inputL=pre38(m,a,N,S)
 assert h5(stable(inputL))=='3493247177342de7524f6feccec2b407e2764271826a9ab0ac0cec90afa7f382'
 frozen,discard=training38(m,a,S)
 del discard
 model={k:z[:3]for k,z in frozen.items()}
 # Ignore run-dependent work counters; seal only objective, number and key digest.
 assert h5(stable(model))=='078e80a6a7279e215bdcfb8be670c0de0c71cd16f71f4c698ed62317c98d7d11'
 check,keys=training38(m,a,S)
 assert {k:z[:3]for k,z in check.items()}==model
 held=hold38(m,a,keys)
 del keys
 assert h5(stable(held))=='1424094289c6f8b211856a33679d307727abf9a34feb5690c76a5b6f292a12cc'
 print(stable(model),end='')
 print(stable(held),end='',flush=True)
 inputU=pre39(m,a,N,S)
 assert h5(stable(inputU))=='5919cfcbdf1ce81d37b5a1a4f30c0d43fb86df54d25613ec64a64be783c5cf32'
 result=run39(m,a)
 assert h5(stable(result))=='193b61f981254c60872717160a62a32ac7d46ee9be172eab3f1b0a5d75d0ba86'
 print(stable(result),end='')

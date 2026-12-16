"""C44-B: pairing held types without changing a single bigram count."""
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

def walk40(b):
 tag=b.tag.rsplit('}',1)[-1]
 if tag in ('note','sic'):return ''
 if tag=='lb':return '\uffff' if b.get('break')=='no'else ' '
 if tag=='choice':return walk40(next(sub for sub in b if sub.tag.rsplit('}',1)[-1]=='corr'))
 t=(b.text or '')+''.join(walk40(sub)+(sub.tail or '')for sub in b)
 return ' '+t+' 'if tag in ('p','head')else t
def load40(z,name,sha):
 with zipfile.ZipFile(z)as ip:
  b=ip.read('alcorpus_0.4.0/'+name+'.xml')
 assert h5(b)==sha
 root=xml.fromstring(b)
 def getText(d):
  raw=re.sub(r'\s*\uffff\s*','',walk40(d))
  t=''.join(c for c in ud.normalize('NFKD',raw)if c!='ـ'and not ud.category(c).startswith('M'))
  return re.findall('[\u0621\u0627-\u063a\u0641-\u064a]+',t)
 return [getText(d)for d in root.iter()if d.tag.rsplit('}',1)[-1]=='div'and d.get('type')=='book']
def arab40():
 z1=Path(sys.argv[3])
 C=load40(z1,'Avic_Canon_ar','014e2f398f5de417a7d692471eb3f34682d754d6c0d44e6ddb76ccf369010b96')
 R=load40(z1,'Aver_Colliget_ar','876ec8801c079c395ac860314bc0983419404b578799eb4db81c03d9f5ff50da')
 assert len(C)==5 and len(R)==7
 return C,R
chars40='ءابتثجحخدذرزسشصضطظعغفقكلمنهويىة'
group40='ءابحدرسصطعفقكلمنهوي'
merge40=dict(zip('تثجخذزشضظغىة','ببححدرسصطعيه'))
def dot40(w):
 return ''.join(('ب'if c in 'ني'else 'ف'if c=='ق'else c)if i+1<len(w)else c for i,c in enumerate(merge40.get(x,x)for x in w))
def convert40(books,mode):
 ar=chars40 if mode=='A'else group40
 assert len(set(ar))==len(ar)
 code={c:'ABCDEFGHIJKLMNOPQRSTUVWXYZabcde'[i] for i,c in enumerate(ar)}
 def conv(w):
  x=w if mode=='A'else dot40(w)
  return ''.join(code[c]for c in x)
 return [[conv(w)for w in d]for d in books],''.join(code.values())
def split40(book):
 return [(j//256%2,tuple(w))for j,w in enumerate(book)if w]
def ctrl40(books,mode):
 (C,R)=books
 c,abc=convert40(C,mode);r,check=convert40(R,mode);assert abc==check
 e={x:abc[(7*i+3)%len(abc)]for i,x in enumerate(abc)}
 assert len(set(e.values()))==len(abc)
 def mk(z):
  P=split40(z)
  return [[tuple(e[c]for c in w)for j,w in P if j==i]for i in (0,1)]
 return c,r,abc,e,mk(c[4]),mk([w for d in r for w in d])

def prep40():
 m,a,N,S=make38()
 books=arab40()
 assert [h5(stable(x))for x in books]==['cbfac06dcc632ee3ffd3a8d5f0ad6cdba153b95d5c43f74db2eea2c33e2d1063','f8a0354c7efd884349c693686a566d762a2b886a24b6f3da7075cdfcbe8e7224']
 assert h5(stable(pre38(m,a,N,S)))=='3493247177342de7524f6feccec2b407e2764271826a9ab0ac0cec90afa7f382'
 corpus={'L':a}
 truth={'L':{chr(97+(7*i+3)%24):c for i,c in enumerate(L38)}}
 ctl={'L':['M','A5'],'A':['A5ar','AR'],'D':['D5ar','DR']}
 al={'L':L38};NS={'L':(N,S)}
 ts=dict((e,(T,Y))for e,T,Y in targets38(m,a))
 pre={'books':{},'models':{},'inputs':{}}
 for mode in 'AD':
  c,r,abc,E,t,y=ctrl40(books,mode)
  al[mode]=abc
  corpus[mode]=c
  ts[ctl[mode][0]]=t
  ts[ctl[mode][1]]=y
  pre['books'][mode]=[[list(map(len,b)),h5(stable(b))]for b in (c,r)]
  truth[mode]={v:k for k,v in E.items()}
  N=mat38((w for z in c[:3] for w in z),abc)
  NS[mode]=N,latin38(N)
 for mode,(n,s)in NS.items():
  pre['models'][mode]=[h5(stable(n)),h5(stable(s))]
 jobs={}
 for e,(t,y)in ts.items():
  K,X,h,stats=extract38(t,y)
  pre['inputs'][e]=stats+[h5(stable(h))]
  jobs[e]=(K,X,h)
 assert len(jobs)==24
 fitinput=({e:(k,x)for e,(k,x,h)in jobs.items()},al,{e:s for e,(n,s)in NS.items()})
 return pre,fitinput,(corpus,ctl,truth,jobs),{e:set(t) for e,(t,y) in ts.items()}
def train40(data):
 M,abc,S=data
 cert={};work={};keys={}
 for mode in 'LAD':
  cert[mode]={};work[mode]={};keys[mode]={}
  for e,(K,X)in M.items():
   assert sum(map(sum,X))*max(max(map(abs,t))for t in S[mode])<10**10
   best,ties,n=solve38(X,S[mode])
   codes=[''.join(abc[mode][i]for i in t)for t in ties]
   assert codes==sorted(codes) and all(len({*t})==10 for t in codes)
   cert[mode][e]=[best,len(codes),h5(stable(codes))]
   work[mode][e]=n
   keys[mode][e]=codes
 prev={k:v for k,v in cert['L'].items()if k not in ('A5ar','AR','D5ar','DR')}
 assert h5(stable(prev))=='078e80a6a7279e215bdcfb8be670c0de0c71cd16f71f4c698ed62317c98d7d11'
 return cert,work,keys
def blocks44(T,h,orient):
 assert orient in 'FB'
 def flip(t):return tuple(t[::-1]if orient=='B'else t)
 train={flip(w)for w in T}
 assert len(h)==len(set(h))
 layers=defaultdict(lambda:defaultdict(dict))
 for i,w in enumerate(h):
  a=flip(w)
  assert len(a)>=3 and a not in train
  layers[a[1]][a[0]][a[2:]]=i
 groups=[];mark=[]
 for y,d in sorted(layers.items()):
  parts=sorted(d,key=lambda x:(-len(d[x]),x))
  for i in range(0,len(parts),2):
   sec=parts[i:i+2];fixed=[];both=[];loc=[]
   for j,x in enumerate(sec):
    for r,a in sorted(d[x].items()):
     if len(sec)<2:k=0
     elif r in d[sec[1-j]]:k=1
     elif (sec[1-j],y)+r in train:k=2
     else:k=3
     loc.append([a,len(groups),j,k])
     if k==3:both.append((j,*[flip((xx,y)+r)for xx in sec]))
     else:fixed.append(tuple(h[a]))
   mark+=sorted(loc)
   groups.append((fixed,both))
 assert sorted(a[0] for a in mark)==list(range(len(h)))
 return groups,mark

def profile44(groups,mark):
 p=[(len(g),sum(j==0 for j,*_ in g)) for f,g in groups]
 mass=math.prod(math.comb(n,k)for n,k in p)
 return [h5(stable(mark)),len(mark),len(p),sum(n for n,k in p),
         sum(n for n,k in p if 0<k<n),sum(0<k<n for n,k in p),mass]

def coef44(rows,k):
 # [x^k] product(t^b + x*t^a), grouped by increment
 C=Counter(a-b for a,b in rows);z=sum(b for a,b in rows)
 out=Counter()
 for g in range(min(C[1],k)+1):
  for l in range(max(0,k-g-C[0]),min(C[-1],k-g)+1):
   out[z+g-l]+=math.comb(C[1],g)*math.comb(C[-1],l)*math.comb(C[0],k-g-l)
 assert sum(out.values())==math.comb(len(rows),k)
 return out
def law44(groups,match):
 allw=Counter({0:1});obs=mov=parts=0;fixed=0
 for w,g in groups:
  fixed+=sum(map(match,w))
  obs+=sum(match(u if j==0 else v)for j,u,v in g)
  rows=[(match(u),match(v))for j,u,v in g]
  k=sum(j==0 for j,u,v in g)
  if 0<k<len(g):mov+=1
  c=coef44(rows,k)
  parts+=int(len(c)>1)
  if len(c)==1 and next(iter(c.values()))==1:fixed2=next(iter(c));allw=Counter({x+fixed2:v for x,v in allw.items()})
  else:
   z=Counter()
   for a,u in c.items():
    for b,v in allw.items():z[a+b]+=u*v
   allw=z
 obs+=fixed
 d=sorted((q+fixed,t)for q,t in allw.items())
 mass=sum(allw.values())
 mu=sum(x*y for x,y in d)
 tail=sum(y for x,y in d if x>=obs)
 same=allw[obs-fixed]
 assert 0<same<=tail<=mass and d[0][0]<=obs<=d[-1][0]
 return [obs,d[0][0],d[-1][0],mass,mu,tail,same,mov,parts,h5(stable(d)),[obs*mass>mu,tail*200<=mass,parts>=8]],d

def check44(T,h,orient,groups,seed):
 def links(w):
  z=[('^',)+tuple(t)+('$',)for t in w]
  return Counter(p for t in z for p in zip(t,t[1:])),Counter(len(t)for t in w)
 z=links(h);T=set(T);orig=set(h)
 def rebuild(assign):
  words=[w for f,g in groups for w in f]
  for (fixed,rows),sel in zip(groups,assign):
   words+=[value[1 if i in sel else 2]for i,value in enumerate(rows)]
  assert len(words)==len(set(words))==len(h) and not (set(words)&T) and links(words)==z
  changed=blocks44(T,sorted(words),orient)[0]
  def spec(part):return [(sorted(f),sorted((a,b)for j,a,b in g),sum(j==0 for j,a,b in g)) for f,g in part]
  assert spec(changed)==spec(groups)
  return tuple(sorted(words))
 sizes=[(len(g),sum(j==0 for j,*_ in g))for f,g in groups]
 actual=[{i for i,r in enumerate(g)if not r[0]}for f,g in groups]
 assert set(rebuild(actual))==orig
 alt=[{i for i in range(n)if i>=n-k}for n,k in sizes]
 rebuild(alt)
 if seed is None:return
 chosen=sorted(set(h))
 def match(w):return int((sum((i+3)*ord(g)for i,g in enumerate(w))+seed*ord(w[-1]))%7<3)
 val,d=law44(groups,match)
 import itertools
 expanded=[itertools.combinations(range(n),k) for n,k in sizes]
 assert math.prod(math.comb(n,k)for n,k in sizes)<=100000
 sets=[rebuild(a)for a in itertools.product(*expanded)]
 assert len(set(sets))==len(sets) and tuple(chosen)in sets
 obs=Counter(sum(match(g)for g in a)for a in sets)
 assert d==sorted(obs.items()) and val[0]==sum(match(g)for g in chosen)
 return [len(sets),len(d)]

def toy44():
 import random,itertools
 r=random.Random(200450)
 sums=[];flags=Counter();counts=collections44=0
 for seed in range(171):
  alphabet='abcde'
  W=list(itertools.product(alphabet,'a',alphabet))+list(itertools.product('ab','b','ab','cd'))
  W+=list(itertools.product('abc','ba','cd','abc','a'))
  r.shuffle(W);T=set(W[0:11]);h=sorted(W[11:19+seed%10])
  for direction in 'FB':
   g,m=blocks44(T,h,direction);profile=profile44(g,m)
   flags.update(t[-1]for t in m)
   row=check44(T,h,direction,g,seed);sums.append([profile,row])
   counts+=row[0]
 assert set(flags)==set(range(4))
 for n in range(0,6):
  for a in itertools.product([(0,0),(0,1),(1,0),(1,1)],repeat=n):
   for k in range(n+1):
    brute=Counter(sum(t[0 if i in u else 1]for i,t in enumerate(a))for u in itertools.combinations(range(n),k))
    assert brute==coef44(a,k)
    collections44+=1
 return [len(sums),counts,collections44,h5(stable(sums)),sorted(flags.items())]
def prep44():
 pre,fits,hold,T=prep40()
 assert h5(stable(pre))=='8d755fc2c63d4db0eaa640368c14175d22009f61d3079f49fbd6d1eafb9d783a'
 inputs={};blocks={}
 for e,(K,X,h)in sorted(hold[3].items()):
  for d in 'FB':
   groups,mark=blocks44(T[e],h,d)
   check44(T[e],h,d,groups,None)
   inputs[e+d]=profile44(groups,mark)
   blocks[e+d]=groups
 return inputs,blocks,fits,hold

def keys44(fits):
 model,_,keys=train40(fits)
 assert h5(stable(model))=='2adc52fa6378f6af540dc9db0598b094036b21a1f0cedfe63bc9de7beb5b346c'
 assert len(model)==3 and all(len(keys[m])==24 and all(len(t)==1 for t in keys[m].values())for m in keys)
 return model,keys

def verdict44(inp,b,hold,keys,parts=False):
 corpus,ctl,truth,jobs=hold
 results={};summary={};gates={}
 for mode in 'LAD':
  V={w for w in corpus[mode][3]if w}
  hits={};tests={}
  for e,(K,X,h)in sorted(jobs.items()):
   c=keys[mode][e][0]
   D=dict(zip(K,c))
   def match(w):return int(''.join(D[x]for x in w)in V)
   hits[e]=sum(map(match,h))
   test=[]
   for d in 'FB':
    row,dist=law44(b[e+d],match)
    assert row[0]==hits[e]and row[3]==inp[e+d][-1]
    test.append(all(row[-1]))
    results[mode+':'+e+':'+d]=row
    if parts:print(stable([mode+':'+e+':'+d,row]),end='',flush=True)
   tests[e]=all(test)
  summary[mode]=h5(stable(hits))
  pos=all(tests[x]for x in ctl[mode])
  neg=not any(tests[x]for x in (ctl['A']+ctl['D'] if mode=='L'else ctl['L']))
  gates[mode]=[pos,neg,{q+s:pos and neg and all(tests[k+q+s]for k in FNS) for q in 'RGP'for s in '+-'}]
 assert len(results)==144
 if parts:print(stable([summary,gates]),end='',flush=True)
 return [results,summary,gates]
def hold40(data,keys):
 corpus,ctl,truth,jobs=data
 perm=ord38()
 out={'tables':{},'within':{},'shared':{},'gates':{},'vocab':{},'perm':h5(stable(perm))}
 for mode in 'LAD':
  V={w.encode('ascii')for w in corpus[mode][3]if w}
  out['vocab'][mode]=[len(V),h5(stable(sorted(w.decode('ascii')for w in V)))]
  records=out['tables'][mode]={}
  for e,(K,X,h)in jobs.items():
   check=truth[mode]if e in ctl[mode]else None
   rows=apply38(V,K,keys[mode][e],perm,h,check)
   lo=[min(x)if x[0]!=None else None for x in zip(*[z[:4]+z[5:]for z in rows])]
   hi=[max(x)if x[0]!=None else None for x in zip(*[z[:4]+z[5:]for z in rows])]
   b=len(h)
   gate=[b>=50,lo[0]*20>=3*b,(hi[3]+1)*200<=4096]
   if check:gate.extend([lo[4]>=8,lo[5]*2>=b])
   records[e]=dict(h=b,n=len(rows),lo=lo,hi=hi,sig=h5(stable(rows)),gates=gate)
  cross=ctl['A']+ctl['D']if mode=='L'else ctl['L']
  ok=all(all(records[e]['gates'])for e in ctl[mode])
  reject=not any(all(records[e]['gates'])for e in cross)
  out['within'][mode]=[ok,reject,ok and reject]
  out['shared'][mode]={}
  out['gates'][mode]={}
  for proc,sign in itertools.product('RGP','+-'):
   v=proc+sign
   names=[e+v for e in FNS]
   same=[]
   for x,y in itertools.combinations(names,2):
    K,W=jobs[x][0],keys[mode][x]
    J,B=jobs[y][0],keys[mode][y]
    P=[(i,J.index(g))for i,g in enumerate(K)if g in J]
    mn=min(sum(t[i]==u[j]for i,j in P)for t in W for u in B)
    same.append([len(P),mn])
   out['shared'][mode][v]=same
   out['gates'][mode][v]=ok and reject and all(all(records[e]['gates'])for e in names)and all(u>=8 and n>=8 for u,n in same)
 # Reconstruct the prior score file, including the earlier precondition on matched controls only.
 rows={k:v for k,v in out['tables']['L'].items() if k not in ('A5ar','AR','D5ar','DR')}
 orig={}
 for v,s in out['shared']['L'].items():
  orig[v]=out['within']['L'][0] and all(all(rows[e+v]['gates'])for e in FNS)and all(i>=8 and j>=8 for i,j in s)
 check=dict(table=rows,compare=out['shared']['L'],control=out['within']['L'][0],gates=orig,perms=out['perm'],A4types=out['vocab']['L'][0])
 assert h5(stable(check))=='1424094289c6f8b211856a33679d307727abf9a34feb5690c76a5b6f292a12cc'
 return out
def toy40():
 t=toy38()
 assert h5(stable(t))=='e4d40f4f75741ab5b298bf078c28eaa796e2aef174d42e8109448364a60ab854'
 assert dot40('بنيق')=='بببق'and dot40('تثجخذزشضظغ')=='ببححدرسصطع'
 assert [dot40(w)for w in ('ققة','يي','نن','ق','ى','بيت','قي','يقين')]==['ففه','بي','بن','ق','ي','ببب','في','بفبن']
 assert len(set(chars40))==31 and len(set(group40))==19 and set(dot40(chars40))<=set(group40)
 assert walk40(xml.fromstring('<p>a<note>b</note>c<lb break="no"/>d<choice><sic>Ab</sic><corr>a</corr></choice></p>'))==' ac\uffffda '
 check=[]
 for mode,z in zip('AD',(chars40,group40)):
  C=[[z,w] for w in [chars40]*7]
  c,r,abc,E,s1,s2=ctrl40((C,C),mode)
  ac={v:k for k,v in E.items()}
  assert ''.join(ac[z]for z in s1[0][1])==c[4][1] and len(ac)==len(z)
  assert len(coll:=set(c[4][0]))==len(z) or mode=='D'
  assert all(c not in abc for c in '^$')
  N=mat38([[a]for a in abc],abc)
  W=latin38(N)
  n=len(abc)+1
  assert W[0][0]==floor38(4,(len(abc)+n)*(1+n))
  X=[[0,1,1,0],[2,0,0,2],[0,0,0,1],[1,1,0,0]]
  b,Q,_=solve38(X,W)
  direct=[v for v in itertools.permutations(range(n-1),3) if direct38(X,W,v)==b]
  assert direct==Q and b==max(direct38(X,W,v)for v in itertools.permutations(range(n-1),3))
  check.append([n,b,len(Q)])
 return [t,check]

def pack44(scores,dist,positions):
 rows,signatures,gates=dist
 for mode,h in signatures.items():
  assert h5(stable({e:r['lo'][0] for e,r in scores['tables'][mode].items()}))==h
 def compact(t):
  obs,left,right,n,s,ge,eq,m,var,sha,flags=t
  return [obs,left,right,s*1000000//n,ge*10**12//n,m,var,int(all(flags))]
 return [scores['within'],scores['gates'],gates,
  {mode:{e:[r['h'],*r['lo']]for e,r in R.items()}for mode,R in scores['tables'].items()},
  {e:compact(t)for e,t in rows.items()}]
if __name__=='__main__':
 assert h5(stable(toy40()))=='98939092ce62104cebec2f3d51a5d4ef3c0aef1b7d85e4de1dfab62559663125'
 assert h5(stable(toy44()))=='f2eef2d4afef1d7ad8f8304220f61556e4fa4fe6468ba18539d503700098c7f5'
 meta,groups,fit,hold=prep44()
 assert h5(stable(meta))=='399dd052231b407524cebe14595af4a53eafcae7425fa970698fd9a4d01849b2'
 first,discard=keys44(fit)
 del discard
 model,keys=keys44(fit)
 assert model==first
 scores=hold40(hold,keys)
 assert h5(stable(scores))=='c8afb25cfdb8bb6d6e183989608b63b6c707522f8a5bea182f1a16ecdb6dc8e5'
 res=verdict44(meta,groups,hold,keys)
 assert h5(stable(res))=='3c609ac738924b6eab753015694b46fc47dd5d5095f04187eb265411cd97b743'
 print(stable(pack44(scores,res,meta)),end='')
 if os.environ.get('SHOW_COUNTS')=='1':
  print(stable(scores),end='')
  print(stable(res),end='')

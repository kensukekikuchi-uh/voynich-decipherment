"""C46-U: threshold reachability for arbitrary single-letter outputs (no injectivity)."""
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

def enter46():
 m,a,n,s=make38()
 assert h5(stable(pre38(m,a,n,s)))=='3493247177342de7524f6feccec2b407e2764271826a9ab0ac0cec90afa7f382'
 V=sorted(set(x for x in a[3]if x))
 assert len(V)==18405
 meta={'vocab':[len(V),h5(stable(V))],'rows':{}}
 jobs={}
 for e,T,Y,truth,ab in targets43(m,a):
  K,X,h,b=extract38(T,Y)
  meta['rows'][e]=b+[h5(stable(h)),(3*len(h)+19)//20]
  jobs[e]=(K,h,{u:truth[u] for u in K} if truth else None)
 assert len(jobs)==22
 return meta,(V,jobs)
def domains46(V,A):
 assert V==sorted(set(V)) and len(A)==len(set(A))
 D=defaultdict(list)
 for j,w in enumerate(V):
  assert w and set(w)<=set(A)
  D[len(w)].append(j)
 return D
def local46(V,h,D):
 cache={}
 ans=[]
 for w in h:
  eq=tuple((i,w.index(x))for i,x in enumerate(w)if w.index(x)!=i)
  key=(len(w),eq)
  if key not in cache:
   cache[key]=[j for j in D[len(w)]if all(V[j][u]==V[j][v]for u,v in eq)]
  ans.append(cache[key])
 return ans
def projection46(V,A,K,h,lists):
 assert len(K)==len(set(K))<=len(A) and len(h)==len(set(h))
 assert all(w and set(w)<=set(K)for w in h)
 total=sum(1 for d in lists if d)
 f=Counter(x for w,d in zip(h,lists) if d for x in set(w))
 order=sorted(K,key=lambda x:(-f[x],K.index(x)))
 B=1+max(1,len(h).bit_length())
 n=len(A);g=max(1,(n-1).bit_length())
 base=(1<<B)-1
 axes=[1<<(i*B)for i in range(n)]
 # One packed integer per partial projection. Subtraction with no borrowing
 # simultaneously tests all n possible extensions, one lane per target.
 allaxes=sum(axes)
 letters=[tuple(A.index(c)for c in v)for v in V]
 mper=(1<<g)-1
 tabs=[defaultdict(dict)for _ in order]
 completed=[defaultdict(dict)for _ in order]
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
   # When this image becomes completely determined, charge any overlap.
   mask=sum(mper<<(i*g)for i,p in keyparts)
   z=completed[keyparts[-1][0]][mask]
   z[r]=z.get(r,())+(rid,)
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
 done=[[(s,t)for s,t in x.items()]for x in completed]
 return (total,order,rect,B,g,allaxes,done),masks

def search46(A,proj,need):
 total,order,rect,B,g,allaxes,done=proj
 n,m=len(A),len(order)
 assert need>=0
 lane=(1<<(B-1))-1
 sentinel=allaxes<<(B-1)
 offset=allaxes*need
 left=[n**(m-j)for j in range(m+1)]
 count=[0]*(m+1)
 cuts=[0]*(m+1)
 def visit(key,depth,up,already):
  count[depth]+=1
  if up<need:
   cuts[depth]+=1
   return None
  if depth==m:
   assert len(already)==up
   return {x:A[(key>>(g*i))&((1<<g)-1)] for i,x in enumerate(order)},up
  packed=up*allaxes
  for mask,D in rect[depth]:
   packed-=D.get(mask&key,0)
  assert packed>=0 and packed&sentinel==0 and total<=lane and need<=lane
  direct=sentinel & ((packed|sentinel)-offset)
  block=n-direct.bit_count()
  count[depth+1]+=block;cuts[depth+1]+=block
  while direct:
   bit=direct&-direct;direct^=bit;j=(bit.bit_length()-1)//B
   child=(packed>>(B*j))&lane
   assert need<=child<=up
   k=key|(j<<(g*depth))
   ids=[]
   for mask,M in done[depth]:
    q=M.get(k&mask)
    if q:ids.extend(q)
   new=already
   if ids:
    new=already.union(ids)
    child-=len(ids)+len(already)-len(new)
   assert len(new)<=child<=up
   witness=visit(k,depth+1,child,new)
   if witness is not None:return witness
  return None
 witness=visit(0,0,total,frozenset())
 covered=sum(a*b for a,b in zip(cuts,left))
 assert covered<=left[0] and (witness is None)==(covered==left[0])
 if witness is None:
  for i in range(m):assert (count[i]-cuts[i])*n==count[i+1]
 return witness,covered,count,cuts
def inspect46(K,h,inv,key):
 hit=[inv[w]for w in (''.join(key[c]for c in w)for w in h)if w in inv]
 return [len(hit),len(set(hit)),len(set(key.values())),h5(stable(''.join(key[x]for x in K))),h5(stable(sorted(set(hit))))]
def solve46(V,A,K,h,need,D,known=None):
 L=local46(V,h,D)
 sig=h5(stable(L))
 inv={w:j for j,w in enumerate(V)}
 if known is not None and inspect46(K,h,inv,known)[1]>=need:
  res=(known,inspect46(K,h,inv,known)[1])
  covered,t,n,masks=0,[],[],0
 else:
  p,masks=projection46(V,A,K,h,L)
  res,covered,t,n=search46(A,p,need)
 ys=None
 if res is not None:
  k,points=res
  assert len(K)==len(k) and set(k)==set(K) and set(k.values())<=set(A)
  ys=inspect46(K,h,inv,k)
  decoded={''.join(k[c]for c in w)for w in h}
  assert len(decoded.intersection(V))==ys[1]==points and points>=need
 return [len(h),need,sum(bool(d)for d in L),sum(map(len,L)),sig,int(res is not None),ys,covered,t,n,masks]
def run46(input46,echo=False):
 V,jobs=input46
 d=domains46(V,L38);r={}
 for e,(K,h,known)in jobs.items():
  r[e]=solve46(V,L38,K,h,(3*len(h)+19)//20,d,known)
  if echo:print(stable([e,r[e]]),end='',flush=True)
  if not r[e][5]:assert r[e][7]==24**10
 assert len(r)==22
 gates={a+b:all(r[k][5]for k in ['M','A5','MH','A5H']+[c+a+b for c in FNS])for a in 'RGP'for b in '+-'}
 return [r,gates]
def toy46():
 import random
 r=random.Random(838191)
 cases=[('abcd','0123',['000','111'],['aaa']),('abcd','0123',['0123','0000','012'],['aabb','aab']),('abcde','0123',['0101','1001','0110','1122'],['abab','baab','abba','aabb']),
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
  V=sorted(set(V));D=domains46(V,A)
  for orient in (1,-1):
   h=sorted(set(w[::orient]for w in W))
   L=local46(V,h,D);P,masks=projection46(V,A,K,h,L)
   # Direct enumeration, including all unused symbols and all partial keys.
   inv={x:j for j,x in enumerate(V)}
   exhaustive=[set()for w in h];best=-1
   for key in itertools.product(A,repeat=len(K)):
    k=dict(zip(K,key));hit=set()
    for i,w in enumerate(h):
     x=''.join(k[c] for c in w)
     if x in inv:
      hit.add(x);exhaustive[i].add(inv[x])
    best=max(len(hit),best);visited+=1
   assert L==[sorted(u)for u in exhaustive]
   total,order,rect,B,g,units,done=P
   for depth in range(len(K)):
    for key in itertools.product(A,repeat=depth):
     ks=dict(zip(order,key))
     possible=lambda w,v:all(ks.get(q,y)==y for q,y in zip(w,v))
     got=sum(any(possible(w,V[j])for j in d)for w,d in zip(h,L))
     prefix=sum(A.index(y)<<(g*i)for i,y in enumerate(key))
     packed=got*units-sum(t.get(prefix&s,0)for s,t in rect[depth])
     for j,y in enumerate(A):

      ks[order[depth]]=y
      want=sum(any(possible(w,V[t])for t in d) for w,d in zip(h,L))
      assert (packed>>(B*j))&((1<<B)-1)==want
      projections+=1
   for need in sorted({0,best,best+1,(3*len(h)+19)//20}):
    res=solve46(V,A,K,h,need,D)
    assert res[5]==int(best>=need)
    receipts.append([len(A),len(K),len(h),need,best,res])
 assert not solve46(['aaa'],'ab','01',['000','111'],2,domains46(['aaa'],'ab'))[5]
 assert solve46(['aabb'],'abcd','0123',['0123'],1,domains46(['aabb'],'abcd'))[6][:3]==[1,1,2]
 return [len(receipts),visited,projections,h5(stable(receipts))]


if __name__=='__main__':
 pr,jobs=enter46()
 assert h5(stable([pr,toy46()]))=='d5541b805e282c76d5d8ee73fdbe183c036d00345d6d1f21802bda81aacf386f'
 result=run46(jobs)
 assert h5(stable(result))=='f855a097449c71f5f3ef386d339a104feb60c25d37881c4f413ef52dd5f63c43'
 print(stable(result),end='')

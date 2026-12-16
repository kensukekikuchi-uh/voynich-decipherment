"""Finite-cipher lexical reachability; read-only, offline."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 3:
    raise SystemExit('replay.py INPUTS ALCORPUS_ZIP')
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
import itertools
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
def extract38(T,Y):
 f=Counter(x for w in T for x in w)
 K=sorted(f,key=lambda c:(-f[c],c))[:10]
 assert len(K)==len(set(K))==10
 X=mat38(T,K)
 Z=sorted(set(Y)-set(T))
 S=set(K);h=[w for w in Z if len(w)>=3 and set(w)<=S]
 result=[len(T),len(Y),len(Z),len(h),h5(stable(T)),h5(stable(Y)),h5(stable(K)),h5(stable(X)),sum(sum(x)for x in X)]
 return K,X,h,result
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
 z1=Path(sys.argv[2])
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
def ms41():
 for e in FNS:
  u=[(int(H[p.split('.')[0]]['B'])%2,w)for b in src22(e,True)for p,w in b]
  assert len(u)=={'ZL':28491,'IT':33383,'RF':32425}[e]
  for d in 'RGP':
   T=[substr38(w,d)for i,w in u if i]
   Y=[substr38(w,d)for i,w in u if not i]
   yield e+d+'+',T,Y
   yield e+d+'-',[w[::-1]for w in T],[w[::-1]for w in Y]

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
 lane=(1<<(B-1))-1
 sentinel=allaxes<<(B-1)
 offset=allaxes*need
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
  assert packed&sentinel==0 and total<=lane and need<=lane
  direct=free & ((packed|sentinel)-offset)
  block=n-depth-direct.bit_count()
  count[depth+1]+=block;cuts[depth+1]+=block
  while direct:
   bit=direct&-direct;direct^=bit;j=(bit.bit_length()-1)//B
   child=(packed>>(B*j))&lane
   assert need<=child<=up
   witness=visit(key|(j<<(g*depth)),depth+1,free^bit,child)
   if witness is not None:return witness
  return None
 witness=visit(0,0,sentinel,total)
 covered=sum(a*b for a,b in zip(cuts,left))
 assert covered<=left[0] and (witness is None)==(covered==left[0])
 if witness is None:
  for i in range(m):assert (count[i]-cuts[i])*(n-i)==count[i+1]
 return witness,covered,count,cuts
def score39(h,ks,V):
 return sum(''.join(ks[c] for c in w)in V for w in h)
def solve39(V,A,K,h,need,dom,known=None):
 D=[dom.get(shape39(w),[])for w in h]
 if known is None or score39(h,known,set(V))<need:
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

def enter41():
 assert h5(Path(sys.argv[2]).read_bytes())=='6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
 books=arab40()
 assert [h5(stable(x))for x in books]==['cbfac06dcc632ee3ffd3a8d5f0ad6cdba153b95d5c43f74db2eea2c33e2d1063','f8a0354c7efd884349c693686a566d762a2b886a24b6f3da7075cdfcbe8e7224']
 meta={};cases={}
 for mode in 'AD':
  c,r,abc,E,t,y=ctrl40(books,mode)
  V=sorted(set(c[3]))
  inverse={v:k for k,v in E.items()}
  inputs={};prep={}
  for n,T,Y in [(mode+'5ar',*t),(mode+'R',*y),*ms41()]:
   K,X,h,b=extract38(T,Y)
   assert len(h)==len(set(h))==b[3]
   inputs[n]=[h5(stable(K)),h5(stable(h)),len(h),(3*len(h)+19)//20]
   known={k:inverse[k]for k in K}if n in (mode+'5ar',mode+'R')else None
   prep[n]=(K,h,known)
  meta[mode]=[h5(stable(c)),h5(stable(r)),h5(stable(V)),len(V),inputs]
  cases[mode]=(abc,V,prep)
 return meta,cases
def run41(cases,echo=False):
 ans={};gates={}
 for mode,(abc,V,prep)in cases.items():
  dom=domains39(V,abc)
  rows=ans[mode]={}
  for e,(K,h,known)in prep.items():
   rows[e]=solve39(V,abc,K,h,(3*len(h)+19)//20,dom,known)
   if echo:print(stable([mode,e,rows[e]]),end='',flush=True)
  assert len(rows)==20
  gates[mode]={q+s:all(rows[k][5]for k in [mode+'5ar',mode+'R']+[e+q+s for e in FNS])for q in 'RGP'for s in '+-'}
 return [ans,gates]
def toy41():
 rec=toy39()
 assert h5(stable(rec))=='47cbf20ada61e4e768fd639b6baabed1eb41d4bb6b832b4b25dc69d6311ee01b'
 assert dot40('بنيق')=='بببق'and dot40('تثجخذشضظغ')=='ببححدسصطع'
 assert dot40('تى')=='بي' and dot40('ققة')=='ففه' and dot40('يني')=='ببي'
 checks=[]
 for mode,z in zip('AD',(31,19)):
  raw=[['تة','قق','ضبث','غنه','عى','نا','ا','ء','يي','شبت']]*7
  c,r,abc,E,t,y=ctrl40((raw,raw),mode)
  inverse={v:k for k,v in E.items()}
  assert len(abc)==len(inverse)==len(E)==z
  assert [''.join(inverse[k]for k in x)for x in t[0]]==c[4]
  assert math.perm(z,10)==(160945136352000 if mode=='A'else 335221286400)
  K='01'
  h=sorted(''.join(p)for n in (3,4,5,6,7)for p in itertools.product(K,repeat=n))
  V=sorted({s.translate(str.maketrans('01',a+b))for s in h[::4]for a,b in [(abc[1],abc[-1]),(abc[0],abc[1])]})
  D=domains39(V,abc)
  best=max(score39(h,dict(zip(K,p)),set(V))for p in itertools.permutations(abc,2))
  fail=solve39(V,abc,K,h,best+1,D)
  ok=solve39(V,abc,K,h,best,D,dict(zip(K,abc[2:4])))
  assert ok[5] and ok[6][0]==best and not fail[5] and fail[7]==z*(z-1)
  cases=[(K,[]),(list('0123456789'),['000'])]
  for chosen,words in cases:
   f=solve39([],abc,chosen,words,1,{})
   assert not f[5] and f[7]==math.perm(z,len(chosen))
  checks.append([z,best,ok[6][1],fail[7]])
 return [rec,checks]

if __name__=='__main__':
 assert h5(stable(toy41()))=='af637e36d1ee97f52cdece67ef3df110032f6f571a13ee433d5666f3b6fb2079'
 p,cases=enter41()
 assert h5(stable(p))=='434755c067a6c070b57f2906a5c9499bd37502e9d508bc1161795ade3782d74b'
 result=run41(cases)
 assert h5(stable(result))=='2e006165b7e66b9bd9991de14ccb0e77850d55ca18868973297c2189915a2ac6'
 print(stable(result),end='')

"""C75-E: ordering intact words conditional on their edge contacts. Offline replay."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 4:
    raise SystemExit('order75.py INPUTS PROMPTUARIUM_HTML TEXTGRID_TEI')
R = Path(sys.argv[1])

def h5(x):
    return hashlib.sha256(x.encode('ascii') if isinstance(x, str) else x).hexdigest()

def stable(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n'
FNS = {'ZL': 'ZL3b-n.txt', 'IT': 'structure/IT2a-n.txt', 'RF': 'calendar/RF1b-er.txt'}
for e, h in zip(FNS, ['bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc', '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5', 'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2']):
    assert h5((R / FNS[e]).read_bytes()) == h
import unicodedata as ud
import xml.etree.ElementTree as xml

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

def fp(x):return h5(stable(x))

import random
from itertools import chain
from fractions import Fraction
alphabet='abcdefghijklmnopqrstuvwxyz_'

import re,html,unicodedata
import xml.etree.ElementTree as ET
import hashlib,sys,json
def sha(z):return hashlib.sha256(z if isinstance(z,bytes)else z.encode('utf-8')).hexdigest()

pt='https://www.uni-giessen.de/de/fbz/fb05/germanistik/absprache/sprachverwendung/gloning/ch/1483pm.htm'
gt='https://textgridlab.org/1.0/tgcrud-public/rest/textgrid%3A4gssq.0/data'
def tokenize(s):
 return re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',s))
def extractP(x):
 # The Plone wrapper varies; pin the entire decoded preformatted block, including its notice.
 raw=x.decode('utf8')
 assert 'personal, scholarly' in raw and 'Do not remove this header' in raw
 block,=re.findall(r'<pre\b[^>]*>(.*?)</pre>',raw,re.S|re.I)
 block=html.unescape(re.sub(r'<[^>]*>','',re.sub(r'<br\s*/?>','\n',block,flags=re.I)))
 assert sha(block)=='a45a56eafecb61075419bcb4559e436b967f3e0883a4e58d92aa6053bb1a25ad'
 pos=[];rows=[]
 for row in block.splitlines():
  seg=row.strip().split(None,1)
  if not seg:continue
  adr=seg[0]
  if not re.fullmatch(r'\d{1,3}[rv][ab]\d\d',adr)or not(0<int(adr[:-4])<=72):continue
  pos.append(adr)
  line=seg[1] if len(seg)>1 else ''
  line=re.sub(r'[-=]\d+','',line)
  line=re.sub(r'/[ADL](?![A-Za-z])','',line)
  assert '/' not in line
  rows.append(tokenize(line))
 assert len(set(pos))==len(rows)==11342 
 assert sum(map(len,rows))==65051
 return pos,rows,[sha('\n'.join(map(' '.join,rows))+'\n'),sha(''.join(u+'\t'+' '.join(w)+'\n' for u,w in zip(pos,rows)))]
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
PHASH=['ee52c5db59c632c81987c8d0b960c0ff312df287dcf5e6829bd2c197819eb0bf','789a17ebd3a3efc6582ba09992baf849e2a4d764b1c816f8e34f2b2eb7019c7c']
GHASH=['47c8e459b6a339d7deb65c8d4129bd1fd8c63108e0d8c4a8f063cf3fcaa64026','8d891df7b8c8f35be08c62a6166ce889050c87d81469c5606f41aee1015ddc90','9323128a09713716dd2968da24067e700e40310d48b5429054192435a5b56691']
def ger(w):
 s=unicodedata.normalize('NFKD',w.lower().replace('ß','ss').replace('ſ','s'))
 s=''.join(c for c in s if not unicodedata.combining(c))
 return s if re.fullmatch('[a-z]+',s) else None
def texts56(Praw,Graw):
 ids,lines,ph=extractP(Praw)
 gs,gh=extractG(Graw)
 assert ph==PHASH and gh==GHASH
 ps=[[],[],[]]
 for h,r in zip(ids,lines):
  i=int(h[:-4]); ps[(i>36)+(i>54)].extend(r)
 def flatten(tree):return [t for blocks in tree for r in blocks for t in r]
 gs=[flatten(gs[:3]),flatten(gs[3:5]),flatten(gs[5:])]
 return {k:[[ger(w)for w in z]for z in arr]for k,arr in [('M',ps),('G',gs)]}
def census56(D):
 def stamp(words):
  return [len(words),words.count(None),len(set(words)-{None}),sha(json.dumps(words,ensure_ascii=True,separators=(',',':'))+'\n')]
 return {t:list(map(stamp,d))for t,d in D.items()}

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
def make_run(tok,d):
 res=[]
 for j,w in enumerate(tok+['']):
  if re.fullmatch('[a-z]+',w):
   if res:
    res.append('@0')
   res.extend(substr38(w,d))
  elif res:
   yield res
   res=[]

def source_ms(edi,d):
 res=[]
 for line in (R/FNS[edi]).read_text().splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)[.]([^.,]+),.P0>(.*)',line)
  if not m:continue
  f,n,y=m.groups()
  toks=[t for t in re.split(r'[.\s]+',re.sub(r'<[^>]*>','',re.sub(r'<[-~]>','.',y)))if t]
  b=int(H[f]['B'])
  res.extend([b,r]for r in make_run(toks,d))
 return res

def generated(r,j,words,alias):
 v='_'.join(words)
 def code(k,x):
  i=alphabet.index(x)
  if not alias:return i
  u=hashlib.sha256(('C63B|%s|%d|%d'%(r,j,k)).encode()).digest()[0]
  return 2*i+u%(26 if i==26 else 2)
 return tuple(code(k,x)for k,x in enumerate(v))

def control68(r,atoms,alias):
 T=[];Y=[]
 for offset in range(0,len(atoms),8):
  u=[]
  for j,x in enumerate(atoms[offset:offset+8]+[None],offset):
   if x:u.append(x)
   elif u:
    (Y if offset//256%2 else T).append(((j-len(u))//256,generated(r,j-len(u),u,alias)))
    u=[]
 return T,Y

def labels72(edi,d):
 res=[]
 for line in (R/FNS[edi]).read_text().splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)[.]([^.,]+),.P0>(.*)',line)
  if not m:continue
  f,n,y=m.groups()
  toks=[t for t in re.split(r'[.\s]+',re.sub(r'<[^>]*>','',re.sub(r'<[-~]>','.',y)))if t]
  b=int(H[f]['B'])
  res.extend([b,H[f]["Q"],f]for r in make_run(toks,d))
 return res

def positions(T,Y,k=96):
 c=Counter(chain.from_iterable(T))
 K=[x for x,f in c.most_common(k)];ix=dict(zip(K,range(len(K))))
 n=[c[x]for x in K];X=counts(T,K)
 Z=[v for v in Y if all(x in ix for x in v)]
 old=set(T)
 U=[v for v in Z if len(v)>=16 and v not in old]
 W=list(dict.fromkeys(U))
 m=[len(T),len(Y),len(K),*map(fp,[n,X,T,Y,K])]
 for row in (Z,U,W):m.append([len(row),sum(len(w)+1 for w in row),fp(row)])
 # All rows retained as anonymous ranks only.
 enc=lambda v:bytes(ix.get(x,len(K))for x in v)
 return (K,n,X,[enc(v)for v in T],[[enc(v) for v in row]for row in (Z,U,W)]),m


from functools import lru_cache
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

def codeword(n,t):
 mass=Counter()
 for x,v in zip(t,n):mass[x]+=v+1
 return [bits(v+1,mass[x]) for x,v in zip(t,n)]

def evaluate(poly,sets,n,t=None,truth=None):
 alias=[0]*len(n)if t is None else codeword(n,t)
 if t is not None:trans=bytes(t)+bytes(256-len(t))
 lookup={}
 out=[]
 for row in sets:
  costs=[]
  ok=0 if truth is not None else None
  for w in row:
   if w not in lookup:
    a,b=poly(w if t is None else w.translate(trans))
    fee0=sum(alias[x]for x in w)
    lookup[w]=(a+fee0,b+fee0)
   costs.append(lookup[w])
   if truth is not None:ok+=int(all(t[i]==truth[i] for i in w))
  out.append([sum(u for u,v in costs),sum(v for u,v in costs),fp(costs),ok])
 return out


def input75():
 D=texts56(Path(sys.argv[2]).read_bytes(),Path(sys.argv[3]).read_bytes())
 assert fp(census56(D))=='8589b1e85dd959b96a64f11a8fd7e1f6ee8d2f8df2b4f7fccd11a02d691a5d9d'
 targets={}
 for r,(_,_,z)in D.items():
  a,b=control68(r,z,False)
  targets[r+'A']=([row for j,row in a],b,26)
 for e,d in product(FNS,'RGP'):
  cols=source_ms(e,d)
  meta=labels72(e,d)
  matches=list(zip(cols,meta,strict=True))
  assert all(b==B for (b,_),(B,q,f)in matches)
  T=[tuple(c)for (b,c),_ in matches if b%2]
  Y=[(q,tuple(c))for (b,c),(_,q,f) in matches if b%2==0]
  targets[e+d+'N+']=(T,Y,'@0')
 review={};records={};pre={}
 for tag,(T,cols,mark)in targets.items():
  Y=[w for g,w in cols]
  (K,n,X,tr,sets),review[tag]=positions(T,Y)
  sep=K.index(mark)
  ix={c:j for j,c in enumerate(K)}
  old=set(T)
  pairs=[(i,g,bytes(ix[x]for x in w))for i,(g,w)in enumerate(cols)
     if len(w)>=16 and w not in old and all(x in ix for x in w)]
  assert [s for _,_,s in pairs]==sets[1]
  split=[[i,g,s.split(bytes([sep]))]for i,g,s in pairs]
  assert all(all(words)for i,g,words in split)
  digest=fp([[i,g,list(map(list,words))]for i,g,words in split])
  pre[tag]=[fp(review[tag]),len(pairs),digest,max(len(w)for i,g,w in split),
      [sum(len(range(j,len(w)-1,2))>=2 for i,g,w in split)for j in (1,2)]]
  records[tag]=tr,sets,n,sep,split
 assert fp(review)=='14e23be1fe665fb13e7f49679f5c90e179201cffd4200914a5730c4c63052075'
 return pre,records

def replay75(records):
 old={tag:evaluate(predict(tr,len(n)+1),sets,n)for tag,(tr,sets,n,sep,split)in records.items()}
 assert fp(old)=='2cacc420cc14e41b6b24e8fb14cb354af5106da88b136fd458310c805b0a4f38'
 return old

# Local order-three scores and exact contact-constrained assignment sums.
from functools import cache
def model75(data,k):
 counts=defaultdict(Counter)
 for w,m in Counter(data).items():
  u=(k+2,)*3+tuple(w)+(k+1,)
  for j in range(3,len(u)):
   for q in range(4):counts[u[j-q:j]][u[j]]+=m
 freqs={word:sum(row.values())for word,row in counts.items()}
 @lru_cache(maxsize=240000)
 def f(a,b,c,d):
  A=counts[()][d]+1
  B=freqs[()]+k+2
  for h in ((c,),(b,c),(a,b,c)):
   A=counts[h][d]*B+8*A
   B=(freqs.get(h,0)+8)*B
  return A,B
 return f

def perm75(m):
 n=len(m);a=[0]*(1<<n);a[0]=1
 for mask in range(1,len(a)):
  row=m[mask.bit_count()-1]
  rem=mask
  while rem:
   b=rem&-rem
   a[mask]+=a[mask-b]*row[b.bit_length()-1]
   rem-=b
 return a[-1]

def lawful75(adjacency,need):
 # Varying contacts have disjoint boundaries. Use only contacts in the observed bag.
 d=len(adjacency);keys=sorted(need)
 code={x:j for j,x in enumerate(keys)}
 fill=[]
 for row in adjacency:
  opts=[]
  for j,((a,b),l,r)in enumerate(row):
   if a in code and b in code and (a!=b or need[a]>=2):
    opts.append((1<<j,code[a],code[b],l,r))
  fill.append(opts)
 fill.sort(key=len)
 @cache
 def step(mask,state):
  k=mask.bit_count()
  if k==d:
   assert sum(state)==0
   return 1,1,1,1
  count=J=L=R=0
  for bit,u,v,l,r in fill[k]:
   if mask&bit or not state[u]or state[v]<=int(u==v):continue
   a=list(state)
   a[u]-=1;a[v]-=1
   n,j0,l0,r0=step(mask|bit,bytes(a))
   count+=n;J+=l*r*j0;L+=l*l0;R+=r*r0
  return count,J,L,R
 out=step(0,bytes(need[x]for x in keys))
 step.cache_clear()
 return out

def gain75(a,b):
 if a==b:return ['1','1',0]
 g=math.gcd(a,b);a//=g;b//=g
 if a<b:v=-bits(a,b)
 else:v=bits(b,a)-int(b!=1 or a&(a-1)!=0)
 return [str(a),str(b),v]

def matrix75(words,k,s,par,f):
 n=len(words)
 indices=list(range(par,n-1,2))
 need=Counter();rows=[];omega=[]
 for pos in indices:
  w=words[pos-1];z=words[pos+1]
  a=w[-2]if len(w)>1 else k+2 if pos==1 else s
  b=w[-1];c=z[0];d=z[1]if len(z)>1 else k+1 if pos+2==n else s
  row=[];rat=[]
  for j in indices:
   u=words[j]
   h=u[0];t=u[-1]
   u2=u[1]if len(u)>1 else s
   v2=u[-2]if len(u)>1 else s
   left1,dl1=f(a,b,s,h);right1,dr1=f(b,s,h,u2)
   left2,dl2=f(v2,t,s,c);right2,dr2=f(t,s,c,d)
   l=left1*left2;r=right1*right2
   pair=((b,h),(t,c))
   if j==pos:need.update(pair)
   row.append((pair,l,r))
   rat.append(Fraction(l*r,dl1*dr1*dl2*dr2))
  rows.append(row)
  lcm=math.lcm(*(u.denominator for u in rat))
  omega.append([u.numerator*(lcm//u.denominator)for u in rat])
 return rows,omega,need

def row75(words,k,s,par,f):
 d=len(range(par,len(words)-1,2))
 if d<2:return [d,1,1,[['1','1',0]]*4]
 m,om,need=matrix75(words,k,s,par,f)
 full=math.factorial(d)
 size,J,L,R=lawful75(m,need)
 left=math.prod(m[i][i][1]for i in range(d))
 right=math.prod(m[i][i][2]for i in range(d))
 old=math.prod(om[i][i]for i in range(d))
 assert 0<size<=full
 return [d,full,size,[gain75(size*left*right,J),gain75(size*left,L),gain75(size*right,R),gain75(full*old,perm75(om))]]

def score75(rows,groups):
 ans=[]
 for method in range(4):
  gt=eq=0;ref=defaultdict(int)
  for (_,_,_,tr),g in zip(rows,groups,strict=True):
   a,b,v=tr[method]
   gt+=int(a)>int(b)
   eq+=a==b
   ref[g]+=v
  p=sum(v>0 for v in ref.values());q=sum(v<0 for v in ref.values())
  tail=sum(math.comb(p+q,r)for r in range(p,p+q+1))
  den=1<<(p+q)
  total=sum(ref.values());m=total-max(ref.values())
  gate=len(rows)-eq>=100 and total>=8*65536 and m>0 and p+q>=12 and tail*200<=den
  ans.append([gt,eq,len(rows)-gt-eq,total,m,p,len(ref)-p-q,q,tail,den,gate])
 return [fp(rows),sum(o>1 for _,o,z,g in rows),sum(z>1 for _,o,z,g in rows),sum(o for _,o,z,g in rows),sum(z for _,o,z,g in rows),ans]

def brute75(words,k,s,par,f):
 idx=list(range(par,len(words)-1,2))
 def per(seq):
  v=(k+2,)*3+tuple(bytes([s]).join(seq))+(k+1,)
  p=Fraction(1)
  for j in range(3,len(v)):p*=Fraction(*f(*v[j-3:j+1]))
  L=R=1
  for j,m in enumerate(v):
   if m==s:
    L*=f(*v[j-2:j+2])[0]
    R*=f(*v[j-1:j+3])[0]
  return (p,L,R,Counter(v[j-1:j+2]for j,x in enumerate(v)if x==s),[Counter(v[j:j+n]for j in range(len(v)-n+1))for n in (1,2,3)])
 p,L,R,real,bags=per(words)
 size=0;sums=[0]*4
 for j in itertools.permutations(idx):
  a=list(words)
  for a1,b1 in zip(idx,j):a[a1]=words[b1]
  q,l,r,c,b=per(a)
  sums[3]+=q
  assert (real==c)==(bags==b)
  if c==real:
   size+=1;assert p*l*r==q*L*R
   sums[0]+=q;sums[1]+=l;sums[2]+=r
 d=len(idx);full=math.factorial(d)
 vals=[]
 for v,t in zip((p*size,L*size,R*size,p*full),sums):
  f0=Fraction(v,t)
  vals.append(gain75(f0.numerator,f0.denominator))
 return [d,full,size,vals]

def toys75():
 from decimal import Decimal,localcontext
 with localcontext()as ctx:
  ctx.prec=90
  for a in range(1,25):
   for b in range(1,17):
    val=gain75(a,b)[2]
    u=Decimal(a)/b
    assert 2**(Decimal(val)/65536)<=u<2**(Decimal(val+1)/65536)
 rng=random.Random(750018)
 k=5;s=4
 def word():return bytes(rng.choices(range(4),k=rng.randint(1,4)))
 T=[bytes([4]).join([word()for _ in range(10)])for t in range(26)]+[bytes([1,4,1,2,4,2,4,3])]*238
 f=model75(T,k)
 case=[[bytes([1])]*8,[bytes([j])for j in [2,3,2,1,2,3,2]], [b'a',b'ab',b'a',b'ac',b'a',b'aa',b'a']]
 case[-1]=[bytes(j-97 for j in w) for w in case[-1]]
 for _ in range(125):
  choices=[word()for j in range(rng.randint(1,8))]
  case.append(rng.choices(choices,k=rng.randint(1,11)))
 n=0;rows=[]
 for seq in case:
  for par in [1,2]:
   out=row75(seq,k,s,par,f)
   assert out==brute75(seq,k,s,par,f)
   n+=out[1];rows.append(out)
 assert any(1<r[2]<r[1]for r in rows) and any(r[3][0][0]!=r[3][0][1]for r in rows)
 for g in (1,7,10):
  groups=[j%g for j in range(len(rows))]
  for method,r in enumerate(score75(rows,groups)[-1]):
   vals=[sum(a[-1][method][2]for a,i in zip(rows,groups)if i==label)for label in range(g)]
   assert sum(vals)==r[3]and min(sum(vals[:i]+vals[i+1:])for i in range(g))==r[4]
   assert r[8]==sum(sum(bits)>=r[5]for bits in product([0,1],repeat=sum(bool(v)for v in vals)))
 return [len(rows),n,384]

def run75(records):
 sc={};cross={}
 for tag,(tr,sets,n,sep,split)in records.items():
  k=len(n);f=model75(tr,k);cases=[];checks=[]
  for par in (1,2):
   rows=[];extra=0
   for _,g,words in split:
    r=row75(words,k,sep,par,f)
    if r[2]>1 and r[0]<=4 and extra<5:
     assert r==brute75(words,k,sep,par,f)
     extra+=1
    rows.append(r)
   cases.append(score75(rows,[g for _,g,_ in split]))
   checks.append(extra)
  sc[tag]=cases;cross[tag]=checks
  f.cache_clear()
 assert sum(map(sum,cross.values()))>0
 return sc,cross

def main75():
 chk=toys75()
 pre,records=input75()
 print(stable([chk,pre]),end='',flush=True)
 assert fp([chk,pre])=='e280fff16a8dba1fa52770402b1ad916bae975eb5eb1e809ce8cd4a0845e6dcf'
 old=replay75(records)
 print(stable(old),end='',flush=True)
 assert fp(old)=='2cacc420cc14e41b6b24e8fb14cb354af5106da88b136fd458310c805b0a4f38'
 sc,cross=run75(records)
 print(stable(sc),end='',flush=True)
 print(stable(cross),end='',flush=True)
main75()

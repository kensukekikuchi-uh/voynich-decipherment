"""C95-Q: masked forced choice conditional on the bag of 4-grams. Offline replay."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 4:
    raise SystemExit('forced95.py INPUTS PROMPTUARIUM_HTML TEXTGRID_TEI')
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


pages90={}
cols90={}
def input75():
 D=texts56(Path(sys.argv[2]).read_bytes(),Path(sys.argv[3]).read_bytes())
 assert fp(census56(D))=='8589b1e85dd959b96a64f11a8fd7e1f6ee8d2f8df2b4f7fccd11a02d691a5d9d'
 targets={}
 for r,(_,_,z)in D.items():
  a,b=control68(r,z,False)
  targets[r+'A']=([row for j,row in a],b,26)
  pages90[r+'A']=[j for j,row in b]
 for e,d in product(FNS,'RGP'):
  cols=source_ms(e,d)
  meta=labels72(e,d)
  matches=list(zip(cols,meta,strict=True))
  assert all(b==B for (b,_),(B,q,f)in matches)
  T=[tuple(c)for (b,c),_ in matches if b%2]
  Y=[(q,tuple(c))for (b,c),(_,q,f) in matches if b%2==0]
  targets[e+d+'N+']=(T,Y,'@0')
  pages90[e+d+'N+']=[p for B,g,p in meta if B%2==0]
 review={};records={};pre={}
 for tag,(T,cols,mark)in targets.items():
  Y=[w for g,w in cols]
  (K,n,X,tr,sets),review[tag]=positions(T,Y)
  sep=K.index(mark)
  ix={c:j for j,c in enumerate(K)}
  old=set(T)
  cols90[tag]=[(i,g,p,bytes(ix[v]for v in y).split(bytes([sep])))for i,((g,y),p) in enumerate(zip(cols,pages90[tag],strict=True))if len(y)>=16 and all(v in ix for v in y)]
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

def ns(u,l):return Counter(u[i:i+l]for i in range(len(u)-l+1))
def twin(u,l):
 c=ns(u,l)
 opts=[q for q,n in c.items() if n>=3 and (l==1 or q[0]!=q[1])]
 if not opts:return None
 q=min(opts,key=lambda v:(-c[v],v))
 blocks=u.split(q)
 assert len(blocks)==c[q]+1
 return q,q.join([blocks[0],*reversed(blocks[1:-1]),blocks[-1]])
def m4(u,v,k):
 f=lambda a:ns(bytes([k+1])*3+a+bytes([k]),4)
 delta=f(u)-f(v)
 return sum(delta.values())
def check68(u,v,l,k):
 assert v[:l]==u[:l] and v[-l:]==u[-l:]
 for j in range(1,l+2):
  assert ns(u,j)==ns(v,j)
 # With BOS and dollar padding, Q_l's entire event ledger is unchanged.
  f=lambda a:ns(bytes([k+1])*(j-1)+a+bytes([k]),j)
  assert f(u)==f(v)
def row68(s,count,m):
 vals=list(s.values())
 a,b,c=(sum(int((v>0)-(v<0)==k)for v in vals)for k in (1,0,-1))
 d=sum(vals);h=d-max(vals,default=0)
 up=sum(math.comb(a+c,t)for t in range(a,a+c+1));den=1<<(a+c)
 return [a,b,c,d,h,up,den,count>=100 and m>=100 and a+c>=12 and h>0 and up*200<=den and 20*d>=65536*m]

def row72(seq,labels,mm):
 out={}
 for g,z in zip(labels,seq,strict=True):out[g]=out.get(g,0)+z
 return row68(out,len(seq),mm)

def swap79(u,p):
 w=u.split(bytes([p]))
 if len(w)<4:return None
 return bytes([p]).join([w[0],*w[-2:0:-1],w[-1]])

def add79(i,g,u,p,s,k,old):
 v=swap79(u,p)
 if v is None:return None
 assert swap79(v,p)==u
 check68(u,v,1,k)
 if s==p:
  b=bytes([s])
  words=u.split(b);other=v.split(b)
  assert words[::len(words)-1]==other[::len(other)-1]
  assert Counter(words)==Counter(other)
 if v==u or v in old:return None
 return (i,g,m4(u,v,k),p,u,v)

def pairs79(k,s,tr,items):
 old=set(tr)
 O=[];A=[];B=[];W=[]
 for i,g,u in items:
  assert u not in old
  r=twin(u,1)
  if r is not None:
   p=r[0][0]
   data=add79(i,g,u,p,s,k,old)
   if data is not None:
    assert twin(data[-1],1)==(r[0],u) and r[1]==data[-1]
    O.append(data)
    (A if p==s else B).append(data)
  data=add79(i,g,u,s,s,k,old)
  if data is not None:W.append(data)
 assert sorted(A+B)==O and set(A)<=set(W)
 return [O,A,B,W]

def pre79():
 base,records=input75()
 assert fp([[256,2205,384],base])=='e280fff16a8dba1fa52770402b1ad916bae975eb5eb1e809ce8cd4a0845e6dcf'
 prior={};allrows={}
 for tag,(tr,sets,n,s,split)in records.items():
  items=[(i,g,u) for (i,g,_),u in zip(split,sets[1],strict=True)]
  cols=pairs79(len(n),s,tr,items)
  prior[tag]=[fp(base[tag]),[[len(rows),sum(r[2]for r in rows),
               fp([[i,g,m,p,list(u),list(v)]for i,g,m,p,u,v in rows])]for rows in cols]]
  allrows[tag]=cols
 return prior,records,allrows

def old79(records,allrows):
 old=replay75(records)
 stamps={}
 for tag,(tr,sets,n,s,split)in records.items():
  pol=predict(tr,len(n)+1)
  scores=[];groups=[];mm=0
  for i,g,m,p,u,v in allrows[tag][0]:
   t1,t3=pol(u)
   y1,y3=pol(v)
   assert t1==y1
   scores.append(y3-t3);groups.append(g);mm+=m
  stamps[tag]=[len(scores),mm,row72(scores,groups,mm)]
 assert fp(stamps)=='602955f3e702c83ec84a12baf4725dd23a7bfcb0e6ac9fb018a37fd3bd61b9af'
 return [fp(old),stamps]

def price79(tr,k):
 cnt=defaultdict(Counter)
 for w in tr:
  u=(k+2,)*3+tuple(w)+(k+1,)
  for i in range(3,len(u)):
   for j in range(4):
    cnt[u[i-j:i]][u[i]]+=1
 den={v:sum(c.values())for v,c in cnt.items()}
 @lru_cache(maxsize=500000)
 def local(a,b,c,d):
  num=cnt[()][d]+1;tot=den[()]+k+2
  out=[]
  for h in [(c,),(b,c),(a,b,c)]:
   num,tot=cnt[h][d]*tot+8*num,(den.get(h,0)+8)*tot
   out.append(bits(num,tot))
  return tuple(out)
 return local

def full79(seq,s,k,f):
 x=(k+2,)*3+tuple(seq)+(k+1,)
 L=[0]*3
 for t in range(3,len(x)):
  p=f(*x[t-3:t+1])
  for j,v in enumerate(p):L[j]+=v
 # Rebuild contributions entirely from the two words beside each explicit boundary.
 a,b=0,0
 words=seq.split(bytes([s]))
 for i,(left,right)in enumerate(zip(words,words[1:])):
  lf=left[-2] if len(left)>1 else s if i else k+2
  rt=right[1] if len(right)>1 else s if i+2<len(words) else k+1
  t=f(lf,left[-1],s,right[0])
  a+=t[1]
  b+=t[2]+f(left[-1],s,right[0],rt)[2]
 return L,a,b

def delta79(pair,s,k,f):
 i,g,m,p,u,v=pair
 a,t,z=full79(u,s,k,f);b,r,h=full79(v,s,k,f)
 assert a[0]==b[0]
 d2,d3=b[1]-a[1],b[2]-a[2]
 if p==s:
  assert (d2,d3)==(r-t,h-z)
 return [i,g,m,d2,d3]

def col79(rows):
 def metric(ds):
  return [sum(v>0 for v in ds),ds.count(0),sum(v<0 for v in ds),
          row72(ds,[r[1]for r in rows],sum(r[2]for r in rows))]
 return [fp(rows),[metric([a for i,g,m,a,b in rows]),metric([b for i,g,m,a,b in rows]),
                   metric([b-a for i,g,m,a,b in rows])]]

def score79(records,cols,replay):
 out={}
 for tag,(tr,sets,n,s,split)in records.items():
  k=len(n);f=price79(tr,k)
  vals=[[delta79(pair,s,k,f)for pair in pairs]for pairs in cols[tag]]
  assert sorted(vals[1]+vals[2])==vals[0]
  out[tag]=a=list(map(col79,vals))
  assert a[0][1][1][3]==replay[1][tag][2]
  for j in range(3):
   for h in range(3):
    assert a[0][1][j][h]==a[1][1][j][h]+a[2][1][j][h]
  f.cache_clear()
 return out

def old80(pre,records,cols):
 old=old79(records,cols)
 sc=score79(records,cols,old)
 receipt=[fp(pre),fp(old),fp(sc)]
 assert receipt==['0fc92ba61995443b3b47cb9d607338331543a85020c54e0d553b54fdf7cd8c7f','ca839576d45bad337f69c47a49d580bcba20a9208e608bf2813266e0d1cc7eca','4a56f5501251a3a1188fea8c1ea53f7456599087541f6869a0ea9bf9d94f0415']
 return receipt



from itertools import permutations
from functools import reduce
import math
from fractions import Fraction as Fr

def fq(x):
 return [x.numerator,x.denominator]

def selection(q):
 allsites=[]
 for i,g,p,v in q:
  for j,w in enumerate(v[1:-1],1):
   if len(w)>=3:allsites.append((i,j,g,p,v[j-1][-1],w,v[j+1][0]))
 assert allsites==sorted(allsites)
 return allsites

def displacement(z):
 n=len(z)
 return Fr(n*n-sum(c*c for c in Counter(x[5]for x in z).values()),n)
def classify90(u,j):
 bins=defaultdict(list)
 for row in u:
  i,k,g,p,b,w,f=row
  bins[g,p if j==0 else None,len(w),w[0],w[-1]].append(row)
 groups=[];met=[]
 for z in bins.values():
  if len({x[5] for x in z})>1:
   groups.append(z);met.append([[v[0],v[1]]for v in z])
 m=sum(map(displacement,groups),Fr(0))
 return [len(groups),sum(map(len,groups)),max(map(len,groups),default=0),fq(m),fp(met)],groups

def pre90():
 table={};jobs={}
 for k,q in cols90.items():
  u=selection(q)
  sig=fp([[i,j,g,p,b,list(w),f]for i,j,g,p,b,w,f in u])
  r=[classify90(u,j)for j in range(2)]
  if len(k)==2:assert r[0]==r[1]
  table[k]=[len(q),len(u),sig,[a for a,b in r]]
  jobs[k]=u,[b for a,b in r]
 return table,jobs

def pair90(c,s,z,w):
 return (c(w[-2],w[-1],s,z[6])[2],c(z[4],s,w[0],w[1])[2])
def train90(rec,jobs):
 cert={}
 for k,(tr,sets,n,s,split)in rec.items():
  f=price79(tr,len(n))
  cert[k]=fp([[i,j,*pair90(f,s,z,z[5])]for z in jobs[k][0]for i,j in [z[:2]]])
  f.cache_clear()
 return cert

def moments90(A):
 n=len(A)
 assert n>=2 and all(len(r)==n for r in A)
 r=list(map(sum,A));col=list(map(sum,zip(*A)))
 total=sum(r);trace=sum(A[j][j]for j in range(n))
 d=Fr(total,n)-trace
 v=Fr(sum((n*n*z-n*r[i]-n*col[j]+total)**2 for i,row in enumerate(A)for j,z in enumerate(row)),n**4*(n-1))
 assert sum(sum(A[i][j]+A[j][i]-A[i][i]-A[j][j] for j in range(i)) for i in range(n))==d*n
 assert v or not d
 return d,v

def aggregate90(dv,den):
 by=defaultdict(Fr);v=Fr(0)
 for g,x,r in dv:
  by[g]+=x;v+=r
 n=len(by)
 pos=sum(c>0 for c in by.values());neg=sum(c<0 for c in by.values())
 num=sum(math.comb(pos+neg,j)for j in range(pos,pos+neg+1))
 sign=1<<(pos+neg)
 d=sum(by.values(),Fr(0))
 lo=d-max(by.values(),default=Fr(0))
 ok=den>=100 and pos+neg>=12 and v>0 and d>0 and lo>0 and 20*d>=65536*den and 200*num<=sign
 return [fq(d),fq(v),pos,n-pos-neg,neg,num,sign,fq(lo),ok]
def price90(c,s,z):
 lr=[[pair90(c,s,x,w[5])for w in z]for x in z]
 return [[[a+b for a,b in row]for row in lr],[[a for a,b in row]for row in lr],[[b for a,b in row]for row in lr]]

def all90(k,s,c,rows,groups):
 tri=[[],[],[]];cyc=0;change={};tab=[];den=Fr()
 for z in groups:
  g=z[0][2];n=len(z)
  assert len({r[2] for r in z})==1
  d=displacement(z);den+=d
  row=[g,n,fq(d)]
  for j,m in enumerate(price90(c,s,z)):
   mu,var=moments90(m);row.extend([fq(mu),fq(var)])
   tri[j].append((g,mu,var))
   if j==0:cyc+=sum(r[(t+1)%n]-r[t]for t,r in enumerate(m))
  assert tri[0][-1][1]==tri[1][-1][1]+tri[2][-1][1]
  tab.append(row)
  for j,r in enumerate(z):change[r[:2]]=z[(j+1)%n][5]
 sums=[0]*3
 for i,g,p,ws in rows:
  obs=bytes([s]).join(ws)
  alt=bytes([s]).join(change.get((i,j),w)for j,w in enumerate(ws))
  assert len(obs)==len(alt)
  if obs==alt:continue
  F=full79(obs,s,k,c)[0];G=full79(alt,s,k,c)[0]
  for j in range(3):sums[j]+=G[j]-F[j]
 assert sums==[0,0,cyc]
 return [cyc,fp(tab),[aggregate90(x,den)for x in tri]]
def score90(rec,jobs):
 scores={}
 for t,(tr,sets,n,s,split)in rec.items():
  c=price79(tr,len(n));scores[t]=[all90(len(n),s,c,cols90[t],gs)for gs in jobs[t][1]]
  c.cache_clear()
 return scores
def toys90():
 rng=random.Random(6890);e=0
 for n in range(2,8):
  for j in range(6):
   v=[[rng.randint(-27,38)for x in range(n)]for y in range(n)]
   if j%2==0:v[0]=v[1]
   if j==2:v=[[i*3-j for i in range(n)]for j in range(n)]
   if j==4:v=[[-x for x in row] for row in v]
   A,B=moments90(v)
   costs=[sum(v[p][q]-v[p][p]for p,q in enumerate(pl))for pl in permutations(range(n))]
   assert A==Fr(sum(costs),len(costs)) and B==Fr(sum(x*x for x in costs),len(costs))-A*A
   e+=len(costs)
 x=[[1,2],[3,1]];y=[[-z for z in t]for t in x]
 assert moments90(x)[1]==moments90(y)[1]>0 and moments90([[0,0],[0,0]])==(0,0)
 assert not aggregate90([],0)[-1]
 for n in (11,12):
  assert aggregate90([(i,Fr(65536),Fr(1,2))for i in range(n)],20*n)[-1]==(n==12)
 s=3;k=4;P=b'\x00';J=b'\x01'
 a=P+P+J;b=P+J+J;d=P+P+P+J
 rows=[(0,'a','x',[P,a,b,a,J]),(1,'a','y',[J,a,d,J,b,P]),(2,'b','x',[P,d,P])]
 u=selection(rows);q,z=classify90(u,0);r,w=classify90(u,1)
 assert q[:3]==[2,5,3]and r[:3]==[1,5,5] and q[3]==[7,3]and r[3]==[12,5]
 tr=[bytes([s]).join(x[-1])for x in rows]
 c=price79(tr,k)
 for classes in (z,w):
  all90(k,s,c,rows,classes)
  for group in classes:
   A=price90(c,s,group)[0]
   mu,var=moments90(A);actual=[];dc=0
   for pl in permutations(range(len(group))):
    alt={q[:2]:group[pl[j]][5]for j,q in enumerate(group)}
    dc+=sum(q[5]!=alt[q[:2]]for q in group)
    m=[0,0,0]
    for i,g,p,words in rows:
     u0=full79(tr[i],s,k,c)[0]
     u1=full79(bytes([s]).join(alt.get((i,j),x)for j,x in enumerate(words)),s,k,c)[0]
     for j in range(3):m[j]+=u1[j]-u0[j]
    assert m[:2]==[0,0]and m[2]==sum(A[j][v]-A[j][j]for j,v in enumerate(pl))
    actual.append(m[2])
   assert displacement(group)==Fr(dc,len(actual))
   assert mu==Fr(sum(actual),len(actual)) and var==Fr(sum(x*x for x in actual),len(actual))-mu*mu
 return [e,q,r]
from itertools import combinations

def within1(a,b):
 if abs(len(a)-len(b))>1:return False
 if len(a)==len(b):return sum(u!=v for u,v in zip(a,b))<=1
 if len(a)>len(b):a,b=b,a
 i=next((j for j,x in enumerate(a)if b[j]!=x),len(a))
 return a[i:]==b[i+1:]

def label91(u,v,Y):
 w=(u[5],v[5])
 assert w[0]!=w[1] and u[:2]<v[:2] and u[2:4]==v[2:4]
 for z in [u,v]:
  i,j=z[:2]
  if any(within1(x,Y[i][k])for x in w for k in (j-1,j+1)):return 2
 if u[0]==v[0]:return 1
 for z in [u,v]:
  i,j=z[:2]
  if any(0<=k<len(Y[i]) and within1(x,Y[i][k])for x in w for k in (j-2,j+2)):return 1
 return 3

def expose91(groups,Y):
 rows=[[],[],[],[]]
 truth=[[],[],[],[]]
 for k,z in enumerate(groups):
  for i,j in combinations(range(len(z)),2):
   a,b=z[i],z[j]
   if a[5]==b[5]:continue
   lab=label91(a,b,Y)
   x,y=sorted((a[5],b[5]))
   row=[a[2],k,len(z),i,j,a[:2],b[:2],list(x),list(y),a[4],a[6],b[4],b[6]]
   for r in ((0,1,3)if lab==3 else(0,lab)):
    rows[r].append(row)
    truth[r].append(int(a[5]!=x))
 def meta(ls):
  return [len(ls),len({r[0]for r in ls}),len({i for r in ls for i in r[5:7]}),
          len({tuple(w) for r in ls for w in r[7:9]}),fp(ls)]
 pre=list(map(meta,rows))
 assert len(rows[0])==len(rows[1])+len(rows[2])
 return pre,(rows,truth)
def select91(jobs):
 data={};payload={}
 for tag,(_,gs)in jobs.items():
  Y={i:w for i,g,p,w in cols90[tag]}
  data[tag],payload[tag]=expose91(gs[0],Y)
 return data,payload

def forecast91(r,s,c):
 g,k,n,i,j,u,v,x,y,b,f,B,F=r
 def cost(t,w,a):
  return c(w[-2],w[-1],s,a)[2]+c(t,s,w[0],w[1])[2]
 A=cost(b,x,f)+cost(B,y,F)
 V=cost(b,y,f)+cost(B,x,F)
 return [A,V,2 if A==V else int(V<A)]
def fit91(rec,data):
 sig={};pred={}
 for t,(tr,sets,n,s,split)in rec.items():
  f=price79(tr,len(n))
  output=[[forecast91(r,s,f)for r in ls]for ls in data[t]]
  f.cache_clear()
  sig[t]=list(map(fp,output));pred[t]=output
 return sig,pred

def test91(x,M,p):
 a=sum(t>0 for t in x);b=sum(t<0 for t in x);n=a+b
 u=sum(math.comb(n,j)for j in range(a,n+1));v=1<<n
 z=sum(x,Fr());h=z-max(x,default=Fr())
 ok=2*M>=100 and n>=12 and h>0 and u*200<=v and 20*z>=p*M
 return [a,len(x)-n,b,u,v,fq(h),ok]

def rate91(rows,forecasts,true):
 sets=defaultdict(lambda:[Fr(),Fr(),Fr()]);ans=[];ns=[0,0,0]
 for r,(u,v,p),a in zip(rows,forecasts,true,strict=True):
  c=0 if p==2 else 1 if p==a else -1
  d=(v-u)if a==0 else (u-v)
  assert c==int(d>0)-int(d<0)
  ns[1-c]+=1;ans.append([a,c,d])
  vals=sets[r[0]]
  for j,q in enumerate([1,c,d]):vals[j]+=Fr(q,r[2])
 ss=[[g,*map(fq,sets[g])]for g in sorted(sets)]
 vals=[[sets[g][j]for g in sorted(sets)]for j in range(3)]
 m,v,d=[sum(x,Fr())for x in vals]
 V=test91(vals[1],m,1);D=test91(vals[2],m,2*65536)
 return [*ns,fp(ans),fp(ss),fq(m),fq(v),fq(d),V,D,V[-1]and D[-1]],sets

def assess91(payload,pred,tbl,scores):
 out={}
 for k,(rows,truth)in payload.items():
  raw=[rate91(r,f,a)for r,f,a in zip(rows,pred[k],truth,strict=True)]
  out[k]=[u for u,g in raw];A,F,C,W=[g for u,g in raw]
  for g in A:assert A[g]==[x+y for x,y in zip(F[g],C[g])]
  assert 2*Fr(*out[k][0][5])==Fr(*tbl[k][3][0][3])
  assert out[k][0][7]==scores[k][0][2][0][0]
 return out

def ed91(a,b):
 r=list(range(len(b)+1))
 for i,x in enumerate(a):
  t=[i+1]
  for j,y in enumerate(b):
   t.append(min(t[-1]+1,r[j+1]+1,r[j]+(x!=y)))
  r=t
 return r[-1]
def toys91():
 words=[bytes(t)for h in range(5)for t in product(range(3),repeat=h)]
 for a,b in product(words,repeat=2):
  assert within1(a,b)==(ed91(a,b)<=1)
 assert test91([Fr(1,2)]*12,Fr(120),1)[-1]
 assert not test91([Fr(1,2)]*12,Fr(121),1)[-1]
 assert not test91([Fr(2)]*11,Fr(100),1)[-1]
 assert test91([],Fr(0),1)==[0,0,0,1,1,[0,1],False]
 assert test91([Fr(1)]*12+[Fr(-1)],Fr(100),1)[3:5]==[14,8192]
 k=8;s=7
 z=b'\x01\x02\x01';v=b'\x01\x03\x01';t=b'\x01\x04\x01'
 l=b'\x05';r=b'\x06'
 yy=[[l,z,r,v,l],[r,t,l,r],[l,v,z,r],[z,l,v,r],[r,z,r]]
 yy=[(i,0,'x',row)for i,row in enumerate(yy)]
 a=selection(yy);met,groups=classify90(a,0)
 Y={i:ws for i,g,p,ws in yy}
 tab,(rows,ans)=expose91(groups,Y)
 assert min(t[0]for t in tab)>0
 def toy(a,b,c,d):return (0,0,(((a+7)*(b+5)^(c+8)*(d+7))%11))
 total=0
 for c in (toy,lambda *a:(0,0,0)):
  s90=all90(k,s,c,yy,groups)
  pred=[[forecast91(row,s,c)for row in rr]for rr in rows]
  m=assess91({0:(rows,ans)},{0:pred},{0:[0,0,0,[met]]},{0:[s90]})
  for row,a,(p,q,choice)in zip(rows[0],ans[0],pred[0]):
   i,j=row[5];i1,j1=row[6]
   dst={h:x[:]for h,x in Y.items()};dst[i][j],dst[i1][j1]=Y[i1][j1],Y[i][j]
   def score(y):return sum(full79(bytes([s]).join(t),s,k,c)[0][2]for t in y.values())
   assert score(dst)-score(Y)==(p-q if a else q-p)
   assert label91(groups[0][row[3]],groups[0][row[4]],Y)==label91(groups[0][row[3]],groups[0][row[4]],dst)
   total+=1
 assert m[0][0][1]==len(rows[0])
 return [len(words)**2,total,[t[0]for t in tab]]


def strings95(runs,k,s):
 d={}
 for i,g,p,ws in runs:
  offsets=[];a=4
  for w in ws:offsets.append(a);a+=len(w)+1
  seq=bytes([k+2])*4+bytes([s]).join(ws)+bytes([k+1])
  assert len(seq)==a
  d[i]=seq,offsets
 return d

def residual95(buff,r,check=False):
 g,cls,n,j1,j2,u,v,x,y,b,f,B,F=r
 assert x<y and len(x)==len(y)>=3 and x[0]==y[0]and x[-1]==y[-1]
 # Mask both occurrences before scanning anything between them.
 xs=bytes(x);ys=bytes(y);deltas=[i for i,(a,c)in enumerate(zip(x,y))if a!=c]
 bases={i:bytearray(buff[i][0])for i in {u[0],v[0]}}
 alt={i:z.copy()for i,z in bases.items()}
 changes=defaultdict(set)
 for (i,j),w,t in [(u,xs,ys),(v,ys,xs)]:
  l=buff[i][1][j];h=l+len(w)
  bases[i][l:h]=w;alt[i][l:h]=t
  changes[i].update(l+a for a in deltas)
 def cmp(d):
  ends={i:{q for j in ix for q in range(j,min(j+d,len(bases[i])))}for i,ix in changes.items()}
  def tally(X):
   return Counter(bytes(z[q-d+1:q+1])for i,z in X.items()for q in ends[i])
  p=tally(bases);q=tally(alt)
  if check:
   def allwords(X):
    return Counter(bytes(z[i-d+1:i+1])for z in X.values()for i in range(4,len(z)))
   P=allwords(bases);Q=allwords(alt)
   assert p-q==P-Q and q-p==Q-P
  return p-q,q-p
 X=(b==B or x[1]==y[1])and(f==F or x[-2]==y[-2])
 p,q=cmp(4)
 assert X==(not p and not q)
 if not X:return None
 p,q=cmp(5)
 out=[[list(y)for y in sorted(a.elements())]for a in [p,q]]
 assert len(out[0])==len(out[1])
 return out

def layout95(rows,truth,runs,k,s,check=False):
 buff=strings95(runs,k,s)
 F={(r[1],r[3],r[4])for r in rows[1]}
 X=[([],[],[])for _ in range(3)]
 for r,a in zip(rows[0],truth[0],strict=True):
  res=residual95(buff,r,check)
  if res is None:continue
  for j in range(3):
   if j>0 and not res[0]:break
   if j==2 and (r[1],r[3],r[4])not in F:continue
   X[j][0].append(r);X[j][1].append(res);X[j][2].append(a)
 def meta(z):
  ls,L,aa=z
  return [len(ls),len({r[0]for r in ls}),len({i for r in ls for i in r[5:7]}),
          len({tuple(w)for r in ls for w in r[7:9]}),fp(ls),fp(L),sum(len(p)for p,q in L),
          sum(u[0]==v[0]and u[1]+1==v[1]for u,v in (r[5:7]for r in ls)),
          sum(r[5][0]!=r[6][0]for r in ls),fq(sum((Fr(1,r[2])for r in ls),Fr()))]
 return list(map(meta,X)),X

def pre95(rec,init,payload):
 groups={};jobs={}
 for t,(_,_,n,s,_)in rec.items():
  desc,j=layout95(*payload[t],cols90[t],len(n),s)
  groups[t]=[init[t][0],*desc];jobs[t]=j
 return groups,jobs

def price95(tr,k):
 cnt=defaultdict(Counter)
 for w in tr:
  u=(k+2,)*4+tuple(w)+(k+1,)
  for i in range(4,len(u)):
   for j in range(5):
    cnt[u[i-j:i]][u[i]]+=1
 den={v:sum(c.values())for v,c in cnt.items()}
 @lru_cache(maxsize=500000)
 def local(a,b,c,d,e):
  num=cnt[()][e]+1;tot=den[()]+k+2
  for h in [(d,),(c,d),(b,c,d),(a,b,c,d)]:
   num,tot=cnt[h][e]*tot+8*num,(den.get(h,0)+8)*tot
  return bits(num,tot)
 return local
def call95(c,L):
 x,y=[sum(c(*e)for e in seq)for seq in L]
 return [x,y,2 if x==y else int(y<x)]
def fit95(rec,ls):
 table={};pred={}
 for t,(tr,_,n,s,_)in rec.items():
  c=price95(tr,len(n))
  pred[t]=[[call95(c,L)for L in z]for z in ls[t]]
  c.cache_clear()
  table[t]=list(map(fp,pred[t]))
 return table,pred
def score95(data,pred):
 return {t:[rate91(X,p,ans)[0]for (X,L,ans),p in zip(groups,pred[t],strict=True)]for t,groups in data.items()}

def toys95():
 legacy=toys91()
 k,s=9,8
 A,B,C,D,Q=(bytes([i])for i in range(1,6))
 x=A+C+B; y=A+D+B
 U=A+C+D+B;V=A+D+D+B;W=A+C+C+B;Z=A+C+C+D+B;P=A+C+D+D+B
 runs=[[B,x,y,A],[B,y,A],[B,x,A],[D,y,C],[D,y,A],[B,x,D],[C,U,A],[D,V,A],[C,W,A],[C,Z,A],[C,P,A],[C,Z,Q],[C,P,D],[A+Q,x,Q+Q],[D+Q,y,C+B],[B,x,A,x,B]]
 seq=[(i,0,'t',w)for i,w in enumerate(runs)]
 _,gr=classify90(selection(seq),0)
 old,(rows,truth)=expose91(gr,{i:w for i,g,p,w in seq})
 pre,sets=layout95(rows,truth,seq,k,s,True)
 valid=set()
 for r in rows[0]:
  *_,a,d,b,f,h,z=r
  valid.add((b==h or a[1]==d[1],f==z or a[-2]==d[-2]))
 assert len(valid)==4
 assert pre[0][0]>pre[1][0]>0 and pre[1][7]>=1 and pre[1][8]>=1
 tr=[bytes([s]).join(ws)for ws in runs]
 c=price95(tr,k)
 uniform=lambda *q:1
 preds=[]
 for X,Ls,ans in sets:
  forecasts=[]
  for r,L in zip(X,Ls):
   u,v,x,y=r[5:9]
   def full(a,b):
    d={i:list(runs[i])for i in {u[0],v[0]}}
    d[u[0]][u[1]]=bytes(a);d[v[0]][v[1]]=bytes(b)
    cost=0
    for e in d.values():
     q=bytes([k+2])*4+bytes([s]).join(e)+bytes([k+1])
     cost+=sum(c(*q[h-4:h+1])for h in range(4,len(q)))
    return cost
   a,b,q=call95(c,L)
   assert a-b==full(x,y)-full(y,x)
   assert call95(uniform,L)[2]==2
   forecasts.append([a,b,q])
  st=rate91(X,forecasts,ans)[0]
  assert Fr(*st[5])==sum((Fr(1,r[2])for r in X),Fr())
  preds.append(st)
 assert test91([Fr(65536)]*12,Fr(120),2*65536)[-1]
 assert not test91([Fr(65536)]*12,Fr(121),2*65536)[-1]
 assert test91([Fr(50,12)]*12,Fr(50),1)[-1] and not test91([Fr(49,12)]*12,Fr(49),1)[-1]
 assert test91([Fr(1)]*11+[Fr(-1)],Fr(120),1)[-1]
 return [legacy,pre,fp(preds)]

def main95():
 toy=toys95()
 p,rec,cols=pre79()
 tbl,jobs=pre90()
 init,payload=select91(jobs)
 assert fp(init)=='4cc79e76039b211ce41a322e2867b26f43ea95aad1979924d9024706eb289ac4'
 group,data=pre95(rec,init,payload)
 pre=[toy,group]
 print(stable(pre),end='',flush=True)
 assert fp(pre)=='260e7d7db38cc6fe3bcb6476c6d803521e5a6bb38351bb2052e5a13f692417bc'
 old=old80(p,rec,cols)
 oldfit=[old,train90(rec,jobs)]
 scores=score90(rec,jobs)
 chk=list(map(fp,[tbl,oldfit,scores]))
 fitted,pred=fit91(rec,{t:x[0]for t,x in payload.items()})
 old91=[chk,fitted]
 oldheld=assess91(payload,pred,tbl,scores)
 checks=list(map(fp,[init,old91,oldheld]))
 assert checks[1:]==['e22f5a09b8b55183e9794e443afac80a430a244d1552a7412fa4f3ebc7bd91b1','179d3d3eec3046fcb35e5e17bec20f0a74fd51c7889d28e02cdc2e4b0d790cff']
 def estimate(z):return fit95(rec,{t:[p for _,p,_ in axes]for t,axes in z.items()})
 out,calls=estimate(data)
 fit=[checks,out]
 print(stable(fit),end='',flush=True)
 assert fp(fit)=='eb9774e4f088e61ffc911b213357cad90b6e9143504bd5c80a75fb461397fece'
 new,again=select91(jobs)
 p2,ready=pre95(rec,new,again)
 assert p2==group and estimate(ready)==(out,calls)
 print(stable(score95(ready,calls)),end='',flush=True)
main95()

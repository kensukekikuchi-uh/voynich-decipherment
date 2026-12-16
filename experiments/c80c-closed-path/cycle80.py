"""C80-C: directed contacts on closed paths. C75-E inputs. Offline replay."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 4:
    raise SystemExit('cycle80.py INPUTS PROMPTUARIUM_HTML TEXTGRID_TEI')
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
def undirected80(words):
 return Counter(tuple(sorted(edge))for edge in zip(words,words[1:]))

def flip80(words,s,old):
 c=Counter(words);x=min(c,key=lambda v:(-c[v],v))
 if c[x]<2:return None
 a=words.index(x);b=len(words)-1-words[::-1].index(x)
 if b-a<3 or len(x)==1 and (a==0 or b+1==len(words)):return None
 other=words[:a+1]+words[a+1:b][::-1]+words[b:]
 if words==other or bytes([s]).join(other)in old:return None
 return a,b,other

def links80(words,s):
 assert words[0]==words[-1]
 edges=list(zip(words,words[1:]))
 assert Counter(a for a,b in edges)==Counter(b for a,b in edges)
 idx=Counter(edges)
 X=Counter();Y=Counter();Z=Counter()
 for (p,q),n in idx.items():
  r=(p[-1],s,q[0])
  X[r]+=n
  Y[((p[-2] if len(p)>=2 else s),)+r]+=n
  Z[r+((q[1]if len(q)>=2 else s),)]+=n
 return X,Y+Z

def ledger80(sub,s):
 x,y=links80(sub,s);a,b=links80(sub[::-1],s)
 return x,y,a,b,sum((y-b).values())

def make80(k,s,tr,split):
 old=set(tr);mark=bytes([s])
 E=[];C=[]
 for i,g,words in split:
  assert words and all(words)
  u=mark.join(words);assert u not in old
  flip=flip80(words,s,old)
  if flip is not None:
   a,b,other=flip
   assert flip80(other,s,old)==(a,b,words)
   assert words[0]==other[0] and words[-1]==other[-1] and Counter(words)==Counter(other)
   assert undirected80(words)==undirected80(other)
   v=mark.join(other);check68(u,v,1,k)
   x,y,r,t,m=ledger80(words[a:b+1],s)
   assert m4(u,v,k)==m
   E.append((i,g,m,u,v,x,y,r,t,a,b))
  if len(words)>=3:
   circ=words+[words[0]]
   x,y,r,t,m=ledger80(circ,s)
   # Rotation and reversal in the formal circular version need not touch the model.
   assert ledger80(words[1:]+words[:2],s)==(x,y,r,t,m)
   assert ledger80(circ[::-1],s)==(r,t,x,y,m)
   C.append((i,g,m,u,None,x,y,r,t,0,len(words)))
 return E,C

def pre80(records):
 pre={};tasks={}
 for tag,(tr,sets,n,s,split)in records.items():
  rows=make80(len(n),s,tr,split)
  tasks[tag]=rows
  pre[tag]=[[len(run),sum(v[2]for v in run),fp([[v[0],v[1],v[-2],v[-1],v[2]]for v in run])]for run in rows]
 return pre,tasks

def price80(z,s,k,f):
 i,g,m,u,v,x,y,r,t,a,b=z
 def cost2(c):
  return sum(w*f(k+2,*q)[1]for q,w in c.items())
 def cost3(c):
  return sum(w*f(*q)[2]for q,w in c.items())
 d2=cost2(r)-cost2(x);d3=cost3(t)-cost3(y)
 if v is not None:
  orig,_,_=full79(u,s,k,f);alt,_,_=full79(v,s,k,f)
  assert [b-a for a,b in zip(orig,alt)]==[0,d2,d3]
 return [i,g,m,d2,d3]

def score80(records,tasks):
 out={}
 for tag,(tr,_,n,s,_)in records.items():
  f=price79(tr,len(n))
  out[tag]=[col79([price80(z,s,len(n),f)for z in run])for run in tasks[tag]]
  f.cache_clear()
 return out

def old80(pre,records,cols):
 old=old79(records,cols)
 sc=score79(records,cols,old)
 receipt=[fp(pre),fp(old),fp(sc)]
 assert receipt==['0fc92ba61995443b3b47cb9d607338331543a85020c54e0d553b54fdf7cd8c7f','ca839576d45bad337f69c47a49d580bcba20a9208e608bf2813266e0d1cc7eca','4a56f5501251a3a1188fea8c1ea53f7456599087541f6869a0ea9bf9d94f0415']
 return receipt

def toys80():
 import random
 rnd=random.Random(1815)
 words=[b'aa',b'bb',b'ac',b'ca',b'b',b'a',b'c']
 s=45;k=100
 t=[words[i]for i in [0,1,2,0,1]]
 assert flip80(t,s,set())[:2]==(0,3)
 assert flip80(t,s,{b'aa-ac-bb-aa-bb'})is None
 assert flip80([b'c',b'a',b'b',b'c'],s,set())is None
 assert flip80([b'bb',b'a',b'c',b'b',b'a',b'aa'],s,set())[:2]==(1,4)
 assert flip80([b'aa',b'b',b'b',b'aa'],s,set())is None
 assert not flip80([b'a',b'b',b'a',b'a'],s,set())
 tr=[b'-'.join(rnd.choices(words,k=4))for _ in range(97)]
 split=[[i,i%13,rnd.choices(words,k=rnd.randrange(3,14))]for i in range(2000)]
 split=[z for z in split if b'-'.join(z[-1])not in tr]
 rows=make80(k,s,tr,split)
 assert len(rows[0])>100 and len(rows[1])>100
 f=price79(tr,k)
 allchecks=[];z=0
 for tests in rows:
  check=[]
  for row in tests:
   r=price80(row,s,k,f)
   check.append(r[2:]);z+=1
   assert r[2] or r[4]==0
  allchecks.append(fp(check))
 # Enumerate an independent full word-product, verifying that arbitrary
 # start/end potentials contribute exactly zero to every closed segment.
 for i,g,seq in split:
  r=flip80(seq,s,set(tr))
  if r is not None:
   a,b,_=r
   sub=seq[a:b+1]
   p={x:rnd.randrange(-20,40)for x in seq};q={x:rnd.randrange(-20,40)for x in seq}
   factor=lambda t:sum(p[u]+q[v]for u,v in zip(t,t[1:]))
   assert factor(sub)==factor(sub[::-1])
 return [list(map(len,rows)),z,allchecks]
def main80():
 toy=toys80()
 p,records,cols=pre79()
 pre,tasks=pre80(records)
 print(stable([toy,pre]),end='',flush=True)
 assert fp([toy,pre])=='a9a1c38b7cf55c9c52583153f05da312c036cafe5544a8acd9469bdbd7651cf2'
 old=old80(p,records,cols)
 print(stable(old),end='',flush=True)
 assert fp(old)=='e8783cca988efda79cac2d682655e26f642e92c70d5662a95e321579db234e57'
 check,tasks=pre80(records)
 assert check==pre and old80(p,records,cols)==old
 sc=score80(records,tasks)
 print(stable(sc),end='',flush=True)
main80()

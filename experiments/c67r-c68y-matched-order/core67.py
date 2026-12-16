"""C67-R: Unknown spaces; predictive cost on withheld runs. Offline replay."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 5:
    raise SystemExit('replay.py INPUTS PROMPTUARIUM_HTML TEXTGRID_TEI COPIALE')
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

import random, numpy as np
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
def direct38(X,S,t):
 k=len(t)
 u=(0,)+tuple(i+1 for i in t);v=tuple(t)+(len(S)-1,)
 return sum(c*S[u[i]][v[j]]for i,row in enumerate(X)for j,c in enumerate(row))

def fee(n):
 f=[0]
 for v in range(1,n+1):f.append(f[-1]+pow(v,128).bit_length()-1)
 return np.array(f,np.int64)
def score(X,S,n,t,penalty):
 masses=[0]*(len(S)-1)
 for a,c in zip(t,n):masses[a]+=c
 return direct38(X,S,t)+sum(int(penalty[x])for x in n)-sum(int(penalty[v])for v in masses)
def solver(tag,X,S,n,restarts=64,check=False):
 k=len(n);q=len(S)-1; R=np.arange(restarts); pen=fee(sum(n))
 def array(v):return np.array(v,np.int64)
 raw=hashlib.shake_256(('C60O|'+tag).encode('ascii')).digest(restarts*k*(1+32*q))
 cut=restarts*k
 t=np.frombuffer(raw[:cut],dtype=np.uint8).astype(np.int64).reshape(restarts,k)%q
 jit=np.frombuffer(raw[cut:],dtype=np.uint8).reshape(32,k,restarts,q)
 Z=array(X);B=array(S)
 H=Z[1:,:k].copy()
 diagonal=H.diagonal().copy()
 np.fill_diagonal(H,0)
 s=B[1:,:q]
 V=(Z[0,:k,None]*B[0,None,:q]+Z[1:,k,None]*B[None,1:,q]+diagonal[:,None]*s.diagonal())
 m=np.zeros((restarts,q),np.int64)
 for i in range(k):m[R,t[:,i]]+=n[i]
 add=sum(int(pen[j]) for j in n)
 hist=[]
 def snap():
  pairs=s[t[:,:,None],t[:,None,:]]
  delta=np.sum(H[None,:,:]*pairs,axis=(1,2))+np.sum(V[np.arange(k)[None,:],t],axis=1)+add-pen[m].sum(axis=1)
  rows=list(zip(delta.tolist(),t.tolist()))
  if check:
   assert all(score(X,S,n,row,pen)==v for v,row in rows)
  hist.append(rows)
 snap()
 for epoch in range(48):
  for v in range(k):
   i=v if epoch%2==0 else k-1-v
   m[R,t[:,i]]-=n[i]
   out=np.einsum('i,rij->rj',H[i],s.T[t])
   into=np.einsum('i,rij->rj',H[:,i],s[t])
   result=out+into+V[i]+pen[m]-pen[m+n[i]]
   if check:
    for r,old in enumerate(t.tolist()):
     exact=array([score(X,S,n,old[:i]+[d]+old[i+1:],pen)for d in range(q)])
     assert np.all(exact-exact[0]==result[r]-result[r,0])
   if epoch<32: result+=jit[epoch,v].astype(np.int64)*((32-epoch)*8*n[i])//256
   t[:,i]=np.argmax(result,axis=1)
   m[R,t[:,i]]+=n[i]
  snap()
 best,bk=min(chain.from_iterable(hist),key=lambda item:(-item[0],item[1]))
 assert best==score(X,S,n,bk,pen)
 assert all(hist[i+1][j][0]>=hist[i][j][0] for i in range(32,48) for j in range(restarts))
 return bk,[best,len(set(bk)),fp(bk),fp(hist)]
def oracle(X,S,n,tag,R):
 q=len(S)-1;k=len(n)
 G=hashlib.shake_256(('C60O|'+tag).encode()).digest(R*k+32*R*k*q)
 A=[[G[r*k+i]%q for i in range(k)]for r in range(R)]
 f=fee(sum(n))
 def rows():return [[score(X,S,n,b,f),b.copy()]for b in A]
 hist=[rows()]
 for e in range(48):
  for v,i in enumerate(range(k)if e%2==0 else reversed(range(k))):
   for r,t in enumerate(A):
    lst=[]
    for d in range(q):
     x=t.copy();x[i]=d
     m=score(X,S,n,x,f)
     if e<32:m+=G[k*R+((e*k+v)*R+r)*q+d]*8*(32-e)*n[i]//256
     lst.append(m)
    t[i]=lst.index(max(lst))
  hist.append(rows())
 return fp(hist)
def toy():
 import itertools,math
 rng=random.Random(157)
 assert counts([(0,0,9,1),(2,), (9,9),(0,9)],(0,1,2))==[[2,0,1,0],[1,0,0,0],[0,0,0,1],[0,0,0,1]]
 trials=0
 for p,q in product(range(1,41),repeat=2):
  f=floor38(p,q); assert Fraction(2)**f<=Fraction(p,q)**64<Fraction(2)**(f+1)
  trials+=1
 for k,q in [(1,3),(3,2),(6,4),(4,4),(7,3)]:
  x=[[rng.randrange(10)for _ in range(k+1)]for _ in range(k+1)]
  x[0][-1]=0
  mat=latin38([[rng.randrange(100) for _ in range(q+1)]for _ in range(q+1)])
  n=[rng.randint(1,100) for _ in range(k)]
  t,row=solver('test',x,mat,n,4,True)
  assert row[-1]==oracle(x,mat,n,'test',4)


 return [trials,5]


from functools import lru_cache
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

def segment(row):
 w=[]
 for t in row.split()+['']:
  if re.fullmatch('[a-z]+[.]{0,2}',t):w.append(t)
  elif w:yield tuple(w);w=[]

def ciphers():
 c=Path(sys.argv[4]).read_bytes()
 assert len(c)==242736 and h5(c)=='10a1d03ae1c85bf06ef1aa7c7ace604bb45e0011263b80b9a4b2333ec0c9f537'
 tb={}
 for x in c.decode("utf-8-sig").splitlines():
  k=x.strip()
  m=re.fullmatch(r'##\s*PAGE\s+(\d+)',k)
  if m:
   pg=int(m[1]);tb[pg]=[];continue
  if not k or k.startswith('#'):continue
  tb[pg].append(x)
 assert list(tb)==list(range(1,106)) and sum(map(len,tb.values()))==1769
 return tuple([w for p,lines in tb.items() if (p-1)%3==r for row in lines for w in segment(row)]for r in (1,2))


def generated(r,j,words,alias):
 v='_'.join(words)
 def code(k,x):
  i=alphabet.index(x)
  if not alias:return i
  u=hashlib.sha256(('C63B|%s|%d|%d'%(r,j,k)).encode()).digest()[0]
  return 2*i+u%(26 if i==26 else 2)
 return tuple(code(k,x)for k,x in enumerate(v))

def control(r,atoms,alias):
 T=[];Y=[]
 for offset in range(0,len(atoms),8):
  u=[]
  for j,x in enumerate(atoms[offset:offset+8]+[None],offset):
   if x:u.append(x)
   elif u:
    (Y if offset//256%2 else T).append(generated(r,j-len(u),u,alias))
    u=[]
 return T,Y
def sample():
 D=texts56(Path(sys.argv[2]).read_bytes(), Path(sys.argv[3]).read_bytes())
 assert fp(census56(D))=='8589b1e85dd959b96a64f11a8fd7e1f6ee8d2f8df2b4f7fccd11a02d691a5d9d'
 refs={}
 for r,(x,v,z) in D.items():
  assert all(x)
  refs[r]=['_'.join(x[i:i+8])for i in range(0,len(x),8)]
 targets={r+c:control(r,z,c=='B')for r,(_,_,z)in D.items()for c in 'AB'}
 targets['C']=ciphers()
 checks={"ITG":["23c1e41cba90a7fecc4025d7ec7a17cd19e5d932f1b3e1a24c2c6ad23b2ee4a4","0d393efeb6831e2050acc692def6d76104f0a4ae30edd19081a1fb900de19f35"],"ITP":["b1c2dba8a086431ea996a04f3804a438cbc5d61524d0a9af569dddfe70845e52","793d3a7a07c63eec0d2377722fbd516a1fd68c03fdaff2f3de76576012982d99"],"ITR":["3057ea39b19d46d6a9241432c5ab6b75d635f7c3467101e3a951fc145f56212e","ac81ff7d57958f6127a3d3d637414b6ea8c2015674815d1e9418bd55dc604980"],"RFG":["6fa946c6a25a8d1350d50bc3d8e7fab79afaa4254af251a6703fe09b02dc6761","9190398426017269cb465042808f51a4509cf76e157389faf93f264192fbf93b"],"RFP":["474914403f73e2b5569dc0b53e8ff83b1b875ccc6cd5473a500ff048f5380ef5","70ff2e419ab51df01ed147b455bf23c03e4c38a3672a85a9af0d89ed0b59c698"],"RFR":["a3d65602071c4ff90c5ed0c3ef9f5bfa401a6c35af8b3a47a38b642cde7366c2","dc19e5696598dadba9090752bdc4b2a9b49a74d274f0354c609ab71cae4377be"],"ZLG":["c24ede480f42af45c9fc4549208dde806a51c255eb2931b83fd3accd2a477bf4","ff04f68ab099bda173b42917d90f17feb1c4b196c886b23cd5c827e659b0a182"],"ZLP":["7f59bf35dd82077d1057b929220d59995502329a12de94e01e26e15ac7e63f93","221c8517f43845cdebe07f66e5da73a441e83d78fad15a25a7ed6e22f3e29e05"],"ZLR":["9a26859664cb09fc0d017d115a518fdbbccc7c112a2656228115b34afbeda0ae","5e30e9e25e6f51a305fea52dddcc73cf0c3de126ff275e5b1f8c05f823a96b24"]}
 assert len(checks)==9
 for e,d in product(FNS,'RGP'):
  blocks=source_ms(e,d)
  sides=[[r for r in blocks if r[0]%2==x]for x in (1,0)]
  assert [fp(y)for y in sides]==checks[e+d]
  for a,b in product('NO','+-'):
   def transform(seq):
    v=tuple(x for x in seq if a=='N' or x!='@0')
    return v if b=='+' else v[::-1]
   targets[e+d+a+b]=tuple([transform(r)for _,r in col]for col in sides)
   assert all(v for col in targets[e+d+a+b]for v in col)
 assert len(targets)==41
 return refs,targets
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

def prepare():
 refs,raw=sample()
 p={'source':{},'target':{}}
 tasks={};models={}
 for j,tr in refs.items():
  assert all(re.fullmatch('[a-z_]+',w)for w in tr)
  N=counts(tr,alphabet);S=latin38(N);models[j]=S
  p['source'][j]=[len(tr),fp(tr),fp(N),fp(S)]
 for target,(T,Y) in raw.items():
  tasks[target],p['target'][target]=positions(T,Y)
 return refs,models,tasks,p

def fit(models,tasks):
 keys={};tr={}
 for tag,(K,n,X,T,sets)in tasks.items():
  for j,S in models.items():
   keys[j+tag],tr[j+tag]=solver(tag,X,S,n)
 assert len(tr)==82
 return keys,tr

# Return the ceiling of 65536*log2(b/a). Enclose each successive
# power in a binary interval; if its relation to 2 is undecided, restart.
@lru_cache(maxsize=400000)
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

def held(refs,tasks,keys):
 rows={};gold={}
 for ref,words in refs.items():
  poly=predict((bytes(alphabet.index(c) for c in w)for w in words),27)
  for tag,(K,n,X,T,sets)in tasks.items():
   branch=ref+tag
   truth=None
   if len(tag)==2:
    truth=[i if tag.endswith('A') else min(i//2,26) for i in K]
    gold[branch]=sum(i==j for i,j in zip(keys[branch],truth))
   rows[branch]=evaluate(poly,sets,n,keys[branch],truth)
  del poly
 for tag,(K,n,X,T,sets)in tasks.items():
  rows['D'+tag]=evaluate(predict(T,len(K)+1),sets,n)
 assert len(gold)==8 and len(rows)==123
 return rows,gold

def gates(refs,tasks,keys,rows,gold):
 win={}
 for tag,(_,_,_,_,sets) in tasks.items():
  delta=lambda typ,a,b,d: d*(rows[b+tag][typ][1]-rows[a+tag][typ][1])>=65536*sum(len(w)+1 for w in sets[typ])
  qualified=min(map(len,sets[1:]))>=100
  winners=[s for s in refs if qualified and all(delta(i,s,v,20)for i in (1,2) for v in refs if v!=s)]
  assert len(winners)<=1
  best=winners[0]if winners else None
  ext=bool(winners and all(delta(i,best,'D',50) for i in (1,2)))
  cal=None
  if len(tag)==2:cal=(best==tag[0]and 5*gold[best+tag]>=4*len(tasks[tag][0]))
  if tag=='C':cal=best=='G'
  win[tag]=[best,ext,cal]
 allcal=all(test for best,ext,test in win.values() if test is not None)
 tests={}
 for d in (''.join(v)for v in product('RGP','NO','+-')):
  subjects=[e+d for e in FNS]
  for ref in refs:
   byEdition=[dict(zip(tasks[t][0],keys[ref+t])) for t in subjects]
   pairs=[]
   for a,b in itertools.combinations(byEdition,2):
    common=a.keys()&b.keys()
    pairs.append([len(common),sum(a[c]==b[c]for c in common)])
   good=[allcal,all(win[t][0]==ref and win[t][1]for t in subjects),
         all(m>=10 and 5*m>=4*k for k,m in pairs)]
   tests[ref+d]=[pairs,good,all(good)]
 flags={r+tag:keys[r+tag][v[0].index('@0')]==26 for tag,v in tasks.items()if tag.endswith(('N+','N-'))for r in refs}
 assert len(flags)==36
 return [win,allcal,tests,flags]

def sanity():
 # Exact-power check: ceil(log2((b/a)**65536)) from the two integers.
 def direct(a,b):
  x,y=pow(a,65536),pow(b,65536)
  e=y.bit_length()-x.bit_length()
  return e+int(x<<e<y)
 cases=[(a,b)for b in range(1,11)for a in range(1,b+1)]
 cases.extend([(7,28),(5,1023),(7,1024),(11,12345)])
 for a,b in cases:assert bits(a,b)==direct(a,b)
 for k in (80,200,600):
  assert bits(1<<k,(1<<k)+1)==1 and bits((1<<k)-1,1<<k)==1
  assert bits(1<<k,(1<<(k+1))-1)==65536
  assert bits(1<<k,(1<<(k+1))+1)==65537
 # Exhaustively compare interpolated loss against a fraction oracle.
 T=[b'\x00\x01',b'\x01',b'\x02',b'\x00\x01'];m=3
 W=[bytes(i) for k in range(5) for i in product(range(m),repeat=k)]
 seqs=[[4]*3+list(w)+[3] for w in T]
 poly=predict(T,m)
 for w in W:
  zz=[4]*3+list(w)+[3];v=[0,0]
  for i in range(3,len(zz)):
   for d in range(4):
    observations=[s[j]for s in seqs for j in range(3,len(s))if s[j-d:j]==zz[i-d:i]]
    f=Fraction(observations.count(zz[i])+1,len(observations)+4) if d==0 else (
      observations.count(zz[i])+8*f)/(len(observations)+8)
    if d in (1,3):v[d//2]+=bits(f.numerator,f.denominator)
  assert tuple(v)==poly(w)
 u,v=(0,1)*8,(0,0)*8
 x,m=positions([(0,1,1,9,0),(1,)], [u,u,(0,), (1,9),v,u[:15]],2)
 K,n,_,T,sets=x
 assert K==[1,0] and T[0]==bytes([1,0,0,2,1]) and list(map(len,sets))==[5,3,2]
 assert sets[2]==[bytes([1,0]*8),bytes([1]*16)]
 assert codeword(n,[1,1])==[bits(4,7),bits(3,7)] and codeword(n,[0,1])==[0,0]
 trial=evaluate(poly,sets,n,[1,1],[1,0])
 for ix,row in enumerate(sets):
  exact=[]
  for w in row:
   l=sum(bits(n[c]+1,7) for c in w)
   exact.append([v+l for v in poly(bytes([1]*len(w)))])
  assert fp(exact)==trial[ix][2] and trial[ix][-1]==0
 groups=list(make_run(['ee','in','?','e','in'],'P'))
 assert groups==[['ee','@0','in'],['e','@0','in']]
 assert [x for x in reversed(groups[0]) if x!='@0']==['in','ee']
 known=['ab']*517;known[253]=known[257]=None
 for alias in (True,False):
  t,y=control('Z',known,alias)
  assert len(t)==34 and len(y)==33
  assert [len(r)for r in (t[31],t[32],t[33],y[0],y[1])]==[14,5,14,2,17]
  f=lambda c:min(26,c//2) if alias else c
  for row in t+y:assert ''.join(alphabet[f(v)]for v in row)=='_'.join(['ab']*((len(row)+1)//3))
  if alias:assert y[1]==generated('Z',258,['ab']*6,alias)
 return [len(cases)+12,len(W),len(sets),toy(),2]
def table(words,q):
 # End marker q doubles as a start history outside the alphabet.
 # Padding q+1 gives the empty suffix after an invalid position.
 port=q+2
 gram=defaultdict(Counter)
 for w in words:
  v=[q]*3+list(w)+[q]
  for i in range(3,len(v)):
   for d in range(4):gram[tuple(v[i-d:i])][v[i]]+=1
 lens={h:sum(c.values())for h,c in gram.items()}
 F=np.zeros((port**3,port),np.int64)
 probs={}
 for h in sorted(gram,key=len):
  if h:
   r=[(gram[h][i]*b+8*a,(lens[h]+8)*b)for i,(a,b) in enumerate(probs[h[1:]])]
  else:r=[(gram[h][i]+1,lens[h]+q+1)for i in range(q+1)]
  probs[h]=r
  step=port**len(h)
  code=sum(c*port**i for i,c in enumerate(reversed(h)))
  F[code::step,:-1]=[bits(a,b)for a,b in r]
 return F.ravel()

def alias(n,t):
 mass=Counter()
 for z,m in zip(t,n):mass[z]+=m+1
 return sum(m*bits(m+1,mass[z])for m,z in zip(n,t))

def charge(n,key,i,q):
 # Base charge with i omitted. Only its destination group changes.
 groups=[[]for j in range(q)]
 for j,r in enumerate(key):
  if i!=j:groups[r].append(n[j])
 def c(xs):
  v=sum(xs)+len(xs)
  return sum(x*bits(x+1,v) for x in xs)
 raw=[c(g) for g in groups]
 base=sum(raw)
 return [base-a+c(g+[n[i]])for g,a in zip(groups,raw)]

def refine(runs,n,t,F,q,check=None):
 k=len(t); port=q+2; T=np.array(t+[q,q+1],np.int64)
 power=np.array([port**3,port**2,port,1],np.int64)
 chunks=Counter()
 for run in runs:
  h=(k,)*3
  for code in run+[k]:
   if code<0:h=(k+1,)*3;continue
   chunks[h+(code,)]+=1
   h=h[1:]+(code,)
 X=np.array(list(chunks),np.int64)
 cnt=np.array(list(chunks.values()),np.int64)
 assert (sum(n)+len(runs))*max(int(F.max()),bits(1,sum(n)+k))*3<2**62
 gramid=T[X]@power
 by=[]
 for i in range(k):
  d=(X==i)@power
  z=np.nonzero(d)[0]
  by.append((z,d[z]))
 def snap():
  raw=T[:k].tolist()
  assert np.array_equal(T[X]@power,gramid)
  total=int(F[gramid]@cnt)+alias(n,raw)
  if check: assert total==check(raw)
  return [total,raw]
 rows=[snap()]
 current=rows[0][0]
 ds=np.arange(q,dtype=np.int64)
 for e in range(8):
  for i in (range(k) if not e%2 else reversed(range(k))):
   old=int(T[i]);loc,delta=by[i]
   allq=gramid[loc][None,:]+(ds[:,None]-old)*delta[None,:]
   g=F[allq]@cnt[loc]
   key=T[:k].tolist()
   changes=charge(n,key,i,q)
   vals=g+np.array(changes,np.int64)
   vals+=current-int(vals[old])
   if check:
    assert vals.tolist()==[check(key[:i]+[z]+key[i+1:])for z in range(q)]
   best=int(vals.argmin())
   assert int(vals[best])<=current
   current=int(vals[best])
   gramid[loc]=allq[best]
   T[i]=best
  rows.append(snap())
  assert rows[-1][0]==current
 h,t=min(rows)
 return t,[h,len(set(t)),fp(t),fp(rows)]

def toy65():
 count=trial=0
 rng=random.Random(65001)
 for q in range(1,6):
  for case in range(14):
   k=1+case//2
   body=[[rng.randrange(q)for j in range(rng.randint(1,12))]for _ in range(16)]
   F=table(body,q)
   runs=[[rng.randrange(-1,k)for i in range(rng.randint(1,9))] for _ in range(3)]
   runs+=[list(range(k))+[-1,-1,0,0,-1],[0,-1],[-1]]
   n=[sum(x.count(i)for x in runs)for i in range(k)]
   G=Counter()
   for line in body:
    v=[q]*3+line+[q]
    for i in range(3,len(v)):
     for d in range(4):G[tuple(v[i-d:i]),v[i]]+=1
   @lru_cache(None)
   def direct(h,x):
    L=sum(G[h,j]for j in range(q+1))
    return ((G[h,x]+8*direct(h[1:],x))/(L+8) if h else Fraction(G[h,x]+1,L+q+1))
   def naive(t):
    v=0
    for run in runs:
     h=(q,)*3
     for x in run+[k]:
      if x<0:h=();continue
      y=q if x==k else t[x]
      p=direct(h,y)
      v+=bits(p.numerator,p.denominator)
      if x!=k:v+=bits(n[x]+1,sum(a+1 for a,b in zip(n,t)if b==y))
      h=(h+(y,))[-3:]
    return v
   t,info=refine(runs,n,[rng.randrange(q)for _ in range(k)],F,q,naive)
   assert naive(t)==info[0]
   count+=1;trial+=8*k*q
 for i in range(61):assert bits(1,1<<i)==65536*i
 tie,inf=refine([[0]],[1],[2],np.zeros(5**4,dtype=np.int64),3)
 assert tie==[0] and inf[0]==0
 return [count,trial,61,1]


def fit67(refs,models,tasks,F):
 orig,stats=fit(models,tasks)
 assert fp(stats)=='e1d56c0ff570810bc91da0cd10107ef5c106f5a1f8e453f4bf5e45d1983e2da4'
 out={};h={}
 for tag,(K,n,X,T,sets)in tasks.items():
  k=len(K)
  train=[[v if v<k else -1 for v in w]for w in T]
  for j in refs:
   b=j+tag
   out[b],h[b]=refine(train,n,orig[b],F[j],27)
 return out,h
def main():
 checks=sanity()+toy65()
 refs,models,tasks,plan=prepare()
 assert fp(plan)=='bf11902ec53f8643c8713d793252b5747bc99e2cc813a9c3ff1bad9ac92abd6a'
 print(stable(plan),end='',flush=True)
 F={r:table([[alphabet.index(z)for z in w]for w in rows],27)for r,rows in refs.items()}
 _,tbl=fit67(refs,models,tasks,F)
 print(stable(tbl),end='',flush=True)
 keys,re=fit67(refs,dict(reversed(list(models.items()))),dict(reversed(list(tasks.items()))),F)
 assert re==tbl
 rows,gold=held(refs,tasks,keys)
 print(stable(rows),end='',flush=True)
 print(stable([gold,gates(refs,tasks,keys,rows,gold),checks]),end='',flush=True)
 return refs,tasks,plan,keys,tbl,rows,gold

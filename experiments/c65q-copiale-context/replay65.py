"""C65-Q. Forward trigram-history refinement, hidden separators: train, replay, then score page alignment.
Read two Copiale and two external German sources; emit digests and counts.
"""
from collections import Counter
from pathlib import Path
from itertools import chain,product
from fractions import Fraction
from functools import lru_cache
import numpy as np
from math import gcd
import sys,re,hashlib,json,random
if not __debug__: raise RuntimeError("Enable assertions")
if len(sys.argv)!=5: raise SystemExit("replay.py COPIALE GERMAN PROMPTUARIUM_HTML TEXTGRID_TEI")
cop49raw=Path(sys.argv[1]).read_bytes()
cop53raw=Path(sys.argv[2]).read_bytes()
assert len(cop49raw)==242736 and hashlib.sha256(cop49raw).hexdigest()=='10a1d03ae1c85bf06ef1aa7c7ace604bb45e0011263b80b9a4b2333ec0c9f537'
assert len(cop53raw)==89504 and hashlib.sha256(cop53raw).hexdigest()=='7ed027ae9af45893e68ed3054528e77f92ff97fd4b039930d34b8bc42cb6c4c2'

def paired(c,d):
 rows=[]
 for raw in (c,d):
  tb={}
  for x in raw.decode("utf-8-sig").splitlines():
   k=x.strip()
   m=re.fullmatch(r'##\s*PAGE\s+(\d+)',k)
   if m:
    pg=int(m[1]);tb[pg]=[];continue
   if not k or k.startswith('#'):continue
   tb[pg].append(x)
  assert list(tb)==list(range(1,106))
  rows.append(tb)
 return rows

alphabet='abcdefghijklmnopqrstuvwxyz_'
def stable(a):
 return json.dumps(a,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n'
def fp(a):
 return hashlib.sha256(stable(a).encode('ascii')).hexdigest()

a,b=paired(cop49raw,cop53raw)
import unicodedata

def german(w):
 w=unicodedata.normalize('NFKD',w.lower().replace('ß','ss').replace('ſ','s'))
 return re.findall('[a-z]+',''.join(k for k in w if not unicodedata.combining(k)))

assert sum(map(len,a.values()))==1769 and all(len(a[x])==len(b[x]) for x in a)
def runs(tag,p,l,row):
 if tag=='C':
  group=[]
  for t in row.split()+['']:
   if re.fullmatch('[a-z]+[.]{0,2}',t):group.append(t)
   elif group:yield tuple(group);group=[]
 else:
  s='_'.join(german(row))
  if not s:return
  def token(j,x):
   d=alphabet.index(x)
   if tag=='A':return d
   u=hashlib.sha256(('C60B|%d|%d|%d'%(p,l,j)).encode()).digest()[0]
   return 2*d+u%(26 if d==26 else 2)
  yield tuple(token(j,x)for j,x in enumerate(s,1))
def collect(tag,res):
 return [(p,l,list(runs(tag,p,l,row)))for p,lines in (a if tag=='C' else b).items()
     if (p-1)%3==res for l,row in enumerate(lines,1)]
def seq(rows):return [w for p,l,words in rows for w in words]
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

def bundle(x):
 assert x and all(x)
 return ['_'.join(x[i:i+8])for i in range(0,len(x),8)]
def intake(tag,N,S):
 T=collect(tag,1);Y=collect(tag,2)
 freqs=Counter(chain.from_iterable(seq(T)))
 K=[t for t,m in freqs.most_common(96)]
 n=[freqs[x] for x in K]
 X=counts(seq(T),K)


 return (T,Y,K,n,X),[len(seq(T)),len(seq(Y)),len(freqs),len(K),fp(n),fp(N),fp(S),fp(X),fp(T),fp(Y),fp(K)]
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

def cuts(raw,vals):
 pos=None
 for i,v in enumerate(raw):
  t=vals.get(v,-1)
  if t==-1:pos=None
  elif t==26:
   if pos is not None and i-pos>=2:
    word=raw[pos:i]
    yield word,''.join(alphabet[vals[c]]for c in word)
   pos=i+1
def render(model,key,new):
 T,Y,K,n,X=model
 tbl=dict(zip(K,key))
 seen={w for run in seq(T)for w,z in cuts(run,tbl)} if new else set()
 return [[p,l,[z for run in runs for w,z in cuts(run,tbl)if w not in seen]]for p,l,runs in Y]
def lcs(A,B):
 prev=[0]*(len(B)+1)
 for x in A:
  v=[0]
  for j,y in enumerate(B):
   v.append(1+prev[j] if x==y else max(prev[j+1],v[-1]))
  prev=v
 return prev[-1]
def aggregate(tables):
 dist={0:1};delta=[]
 for page,row in tables:
  local=Counter(row);nxt=Counter()
  for val,m in local.items():
   for x,w in dist.items():nxt[x+val]+=m*w
  dist=nxt
  delta.append(row[0]-Fraction(sum(row),len(row)))
 D=sum(row[0]for page,row in tables)
 adv=sum(delta)-max(delta)
 up=sum(w for x,w in dist.items() if x>=D)
 den=sum(dist.values())
 assert den==__import__('math').prod(len(row) for page,row in tables)
 assert sum(delta)==D-Fraction(sum(x*w for x,w in dist.items()),den)
 return [D,up,den,adv.numerator,adv.denominator,fp(tables),fp(sorted(dist.items()))]
def rotations(out,truth):
 bypage={}
 for p,l,row in out:
  target=bypage.setdefault(p,[]);assert l==len(target)+1;target.append(row)
 tables=[]
 for p,rows in bypage.items():
  n=len(rows);G=truth[p]
  assert len(G)==n
  tables.append([p,[sum(lcs(row,G[(j+d)%n])for j,row in enumerate(rows))for d in range(n)]])
 return aggregate(tables)

def compare(sec,guess,weight):
 return [sum(weight[x]for x in s)for s in (sec&guess,guess,sec)]
def adequate(v):
 i,p,r=v
 return p>0 and r>0 and 4*i>=3*max(p,r)
def held(model,tag,key):
 T,Y,K,n,X=model
 if tag=='C':
  refs=set("abcdefghijklmnopqrstuvwxyz")-set("dgjz")|{"ds","ft","gs","longs","zs"}
  assert len(refs)==27
  blanks=refs&set(K)
  letter=None
 else:
  plain=[x if tag=='A' else min(x//2,26) for x in K]
  blanks={x for x,v in zip(K,plain)if v==26}
  letter=sum(d==correct for d,correct in zip(key,plain))
 predicted={x for x,d in zip(K,key)if d==26}
 types=compare(blanks,predicted,Counter(K))
 occ=compare(blanks,predicted,Counter(chain.from_iterable(seq(Y))))
 ok=adequate(types)and adequate(occ)and(letter is None or 5*letter>=4*len(K))
 truth={p:list(map(german,ls))for p,ls in b.items()if (p-1)%3==2}
 score=[]
 for new in (False,True):
  out=render(model,key,new)
  h=len(seq(out)); vals=rotations(out,truth)
  D,up,den,adv=vals[:4]
  assert 0<=D<=h
  own=h>=(600 if new else 1500) and 10*D>=(1 if new else 3)*h and 1000*up<=den and adv>0
  score.append([h,*vals,own]);ok=ok and own
 return [letter,types,occ,score,ok]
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
 def subseqs(seq):
  return {seq[:0]+tuple(seq[l]for l in range(len(seq))if i>>l&1) for i in range(2**len(seq))}
 sequences=[z for n in range(6)for z in product('ab',repeat=n)]
 pieces={x:subseqs(x) for x in sequences}
 for x,y in product(sequences,repeat=2):
  assert lcs(x,y)==max(map(len,pieces[x]&pieces[y]))
 for h in range(2,6):
  rows=[[rng.randrange(7)for _ in range(h)]for i in range(h)]
  freq=Counter(sum(z)for z in product(*rows))
  r=aggregate(list(enumerate(rows)))
  assert fp(sorted(freq.items()))==r[-1] and sum(freq.values())==r[2]
 vals={0:26,1:1,2:0,4:1}
 z=(0,1,1,0)
 assert list(cuts((1,1,0,1,0,0,1,1,3,0,1,2,0,2),vals))==[((1,2),'ba')]
 assert list(runs('C',1,1,'xy xy X b u. 34 d'))==[('xy','xy'),('b','u.'),('d',)]
 dummy=[[(1,1,[z])],[(3,1,[z,(0,4,4,0)])],list(vals),[],[]]
 assert render(dummy,list(vals.values()),True)==[[3,1,['bb']]]
 for guessed,expected in [({1,2},True),({1},False),({3},False), (set(),False)]:
  assert adequate(compare({1,2},guessed,Counter({1:4,2:4,3:4})))==expected
 assert adequate([3,4,4])and not adequate([0,0,0])
 return [trials,5,len(sequences)**2,sum(i**i for i in range(2,6)),9]

def checks():
 for k in (1,7,8,9,15,16,17,127,128,129):
  body=['abc'[i%3] for i in range(k)]
  u=bundle(body)
  assert len(u)==(k+7)//8 and '_'.join(u)=='_'.join(body)
  n=counts(u,alphabet);s=latin38(n)
  assert sum(n[0])==sum(r[-1] for r in n)==len(u)
  assert sum(r[26]for r in n)==sum(n[27])==k-len(u)
  assert sum(map(sum,n))==2*k
  for i,j in ((0,0),(1,26),(27,0),(1,27)):
   v=(n[i][j]+1)**2
   w=(sum(n[i])+28)*(sum(r[j]for r in n)+28)
   assert Fraction(2)**s[i][j]<=Fraction(v,w)**64<Fraction(2)**(s[i][j]+1)
 return toy()+[10]
def training(packs):
 info={};keys={}
 for tag,(model,S) in packs.items():
  T,Y,K,n,X=model
  t,s=solver(tag[1],X,S,n)
  keys[tag]=t
  info[tag]=s+[fp(render(model,t,new))for new in(False,True)]
 return keys,info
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


from collections import defaultdict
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
   changes=[alias(n,key[:i]+[z]+key[i+1:]) for z in range(q)]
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

def newtrain(pack,language):
 original,tbl=training(pack)
 assert fp(tbl)=='c3594ccc4d93c05bba55c598423fefa4f9a165c8c0614ee25e368b18b93c909a'
 keys={};info={}
 for tag,(data,s) in pack.items():
  T,Y,K,n,X=data
  x={w:i for i,w in enumerate(K)}
  runs=[[x.get(w,-1)for w in row]for row in seq(T)]
  t,res=refine(runs,n,original[tag],language[tag[0]],len(alphabet))
  keys[tag]=t
  info[tag]=res+[fp(render(data,t,new))for new in(False,True)]
 return keys,info
def main():
 D=texts56(Path(sys.argv[3]).read_bytes(),Path(sys.argv[4]).read_bytes())
 assert fp(census56(D))=='8589b1e85dd959b96a64f11a8fd7e1f6ee8d2f8df2b4f7fccd11a02d691a5d9d'
 pack={};data={}
 tagcheck={"A":"4c8f9d2d2da267fdb5788f82ab99f56e86d73d95bc141d4dd7c30c31749324f1","B":"f852d61608bb517807d7d2843159d90141ccd469f25eb79b2fdb16f412d1e25d","C":"03d5ac026829f435a7efa4bb53449fb91f9a85b97518dca2e89686635f9c90f6"}
 for r in 'MG':
  N=counts(bundle(D[r][0]),alphabet);S=latin38(N)
  for c in 'ABC':
   inputs,arr=intake(c,N,S)
   assert fp(arr[:5]+arr[7:])==tagcheck[c]
   pack[r+c]=inputs,S
   data[r+c]=arr
 assert fp(data)=='1456bc0bdff37dc1194a1977dc82c75c6c50f2b7059d747897879e872ae1d2be'
 plan=[data,checks(),toy65()]
 print(stable(plan),end='',flush=True)
 language={r:table([[alphabet.index(z)for z in w]for w in bundle(D[r][0])],27)for r in 'MG'}
 _,tbl=newtrain(pack,language)
 print(stable(tbl),end='',flush=True)
 keys,re=newtrain(dict(reversed(list(pack.items()))),language)
 assert re==tbl
 score={tag:held(model,tag[1],keys[tag])for tag,(model,S) in pack.items()}
 print(stable(score),end='',flush=True)
main()

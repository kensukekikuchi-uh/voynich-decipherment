"""C59-T. External German models: train, replay, then score page alignment.
Read the two original files (cipher, deciphered German); emit digests and counts.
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
if len(sys.argv)!=5: raise SystemExit('replay.py COPIALE GERMAN PROMPTUARIUM_HTML TEXTGRID_TEI')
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

alphabet='abcdefghijklmnopqrstuvwxyz'
def stable(a):
 return json.dumps(a,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n'
def fp(a):
 return hashlib.sha256(stable(a).encode('ascii')).hexdigest()

a,b=paired(cop49raw,cop53raw)
import unicodedata
bound=set("abcdefghijklmnopqrstuvwxyz")-set("dgjz")|{"ds","ft","gs","longs","zs"}
def german(w):
 w=unicodedata.normalize('NFKD',w.lower().replace('ß','ss').replace('ſ','s'))
 return re.findall('[a-z]+',''.join(k for k in w if not unicodedata.combining(k)))
def segment(line):
 out=[];ok=False;seq=[]
 for tok in line.split():
  if tok in bound:
   if seq and ok:out.append(tuple(seq))
   seq=[];ok=True
  elif re.fullmatch('[a-z]+[.]{0,2}',tok):seq.append(tok)
  else:
   seq=[];ok=False
 return out

assert sum(map(len,a.values()))==1769 and all(len(a[x])==len(b[x]) for x in a)
def recode(tag,p,l,words):
 for w,word in enumerate(words,1):
  yield tuple(ord(x)-97 if tag=='A' else 2*(ord(x)-97)+(hashlib.sha256(
    ('C57B|%d|%d|%d|%d'%(p,l,w,j)).encode('ascii')).digest()[0]&1)
    for j,x in enumerate(word,1))
def collect(tag,res):
 return [(p,l,segment(row) if tag=='C' else list(recode(tag,p,l,german(row))))
  for p,lines in (a if tag=='C' else b).items() if (p-1)%3==res for l,row in enumerate(lines,1)]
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

def intake(tag,N,S):
 T=collect(tag,1);Y=collect(tag,2)
 freqs=Counter(chain.from_iterable(seq(T)))
 K=[t for t,m in freqs.most_common(48)]
 n=[freqs[x] for x in K]
 X=counts(seq(T),K)
 assert len(seq(T))==(3267 if tag=='C' else 4461)
 assert len(seq(Y))==(3236 if tag=='C' else 4336)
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
 raw=hashlib.shake_256(('C57C|'+tag).encode('ascii')).digest(restarts*k*(1+32*q))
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

def render(model,key,new,adjudicate=False):
 T,Y,K,n,X=model
 dec=dict(zip(K,[alphabet[i]for i in key]))
 seen=set(seq(T)) if new else set()
 H=0;correct=0;out=[]
 for p,l,words in Y:
  line=[]
  for j,word in enumerate(words):
   if len(word)<2 or word in seen:continue
   H+=1
   if any(t not in dec for t in word):continue
   got=''.join(dec[t] for t in word)
   if adjudicate:correct+=got==german(b[p][l-1])[j]
   line.append(got)
  out.append([p,l,line])
 return out,H,correct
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
def held(model,tag,key):
 T,Y,K,n,X=model;synthetic=tag in 'AB'
 letter=sum(d==(t if tag=='A' else t//2) for t,d in zip(K,key))if synthetic else None
 truth={p:list(map(german,ls))for p,ls in b.items()if (p-1)%3==2}
 rec=[];ok=True
 for new in (False,True):
  out,H,exact=render(model,key,new,synthetic)
  h=len(seq(out))
  vals=rotations(out,truth)
  D,up,den,adv=vals[:4]
  assert exact<=D<=h<=H
  passed=(h>=300 and 2*h>=H and 10*D>=(1 if new else 3)*h and 1000*up<=den and adv>0)
  ok=ok and passed
  rec.append([H,h,exact if synthetic else None,*vals,passed])
 if synthetic:ok=ok and letter*5>=len(K)*4 and 10*rec[0][2]>=7*rec[0][1]
 return [letter,rec,ok]
def oracle(X,S,n,tag,R):
 q=len(S)-1;k=len(n)
 G=hashlib.shake_256(('C57C|'+tag).encode()).digest(R*k+32*R*k*q)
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
 return [trials,5,len(sequences)**2,sum(i**i for i in range(2,6))]
def training(packs):
 info={};keys={}
 for tag,((T,Y,K,n,X),S) in packs.items():
  t,s=solver(tag[1],X,S,n)
  keys[tag]=t
  info[tag]=s+[fp(render(packs[tag][0],t,new)[0])for new in(False,True)]
 return keys,info
def main():
 pack={};data={}
 D=texts56(Path(sys.argv[3]).read_bytes(),Path(sys.argv[4]).read_bytes())
 assert fp(census56(D))=='8589b1e85dd959b96a64f11a8fd7e1f6ee8d2f8df2b4f7fccd11a02d691a5d9d'
 for r in 'MG':
  N=counts((z for z in D[r][0]if z),alphabet)
  S=latin38(N)
  for s in 'ABC':
   tag=r+s
   raw,pos=intake(s,N,S)
   assert (pos[:5]+pos[7:])=={"A":[4461,4336,26,26,"218e40703085eb79dc6612b0aee8d2ce59a4c1818ea48aced4ebc4686b7cf690","aea8f8bd38de6e92b5648d59cc9c96f236153f7367ea60dc0aa1a96c3db3c811","3fd31272cda7afa40ffe5857feea933ff1d3ac56c24b6a8d8e887e907ad61e4a","8f38d9be8d21b365bea966a6c7bc61a6fc635594a8138a4fddde17f27cd0778c","38da1296d57b16fa3562c75f8e1360b267fa9c1dc32d7ebc70e25861c4999fe1"],"B":[4461,4336,52,48,"aded3a286864570685235b56224477b3e1addfd42630ed78dc740ba85cffef84","3da2db8102e0bae7a95933f51d0017c8cd349b2e3b90e31a5365b8ee622d56a2","08319e5a3545d183555d837f66600e0d1a5db2e7d174b98f7966423aade9c3c9","231b751d915a4f15f9b1b8406bfb886fbf6faedb69e16db817c72dc345f58b04","76b7f8363149182da3c60fd0263634bb6aa201afc5fc6c7ca4c6b9f73677d23d"],"C":[3267,3236,65,48,"e0465a29e6b89342eebea4cfd8219893ca4e7fc1208dbb561789f31cafb82f63","ae820f842543775b1ba29f06b649a19f7c08faa0d8a6be73284966fb884a45c5","a7cbb065821c54e6c625164a415ac28c5aa81a608ebe04563e58cf1285e1fb57","370b8772ee94338928fcfc8a1cb3a3339efc42968e842db829ada5d076d3f3c3","dad43ba18147d93fcc468e7ad34ee083276224be1f96b6f4d31467a078ac4c85"]}[s]
   pack[tag]=(raw,S);data[tag]=pos
 plan=[data,toy()]
 print(stable(plan),end='',flush=True)
 _,tbl=training(pack)
 print(stable(tbl),end='',flush=True)
 keys,re=training(dict(reversed(list(pack.items()))))
 assert re==tbl
 score={tag:held(model,tag[1],keys[tag])for tag,(model,_) in pack.items()}
 for tag,v in score.items():assert [row[0]for row in v[1]]=={"A":[4283,1093],"B":[4283,2435],"C":[3173,1694]}[tag[1]]
 print(stable(score),end='',flush=True)
main()

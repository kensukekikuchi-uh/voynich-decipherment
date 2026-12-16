"""C60-O. Hidden separators and letters: train, replay, then score page alignment.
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
if len(sys.argv)!=3: raise SystemExit("replay.py COPIALE GERMAN")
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

refs=['_'.join(german(row)) for p,lines in b.items()if (p-1)%3==0 for row in lines]
N=counts([s for s in refs if s],alphabet);S=latin38(N)
assert sum(len(s.split('_'))for s in refs if s)==4478
def intake(tag):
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
def training(packs):
 info={};keys={}
 for tag,(T,Y,K,n,X) in packs.items():
  t,s=solver(tag,X,S,n)
  keys[tag]=t
  info[tag]=s+[fp(render(packs[tag],t,new))for new in(False,True)]
 return keys,info
def main():
 pack={};data={}
 for tag in 'ABC':pack[tag],data[tag]=intake(tag)
 plan=[data,toy()]
 print(stable(plan),end='',flush=True)
 _,tbl=training(pack)
 print(stable(tbl),end='',flush=True)
 keys,re=training(dict(reversed(list(pack.items()))))
 assert re==tbl
 score={tag:held(model,tag,keys[tag])for tag,model in pack.items()}
 print(stable(score),end='',flush=True)
main()

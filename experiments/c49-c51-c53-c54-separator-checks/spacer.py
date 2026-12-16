"""C53-S: line shape calibration with an unknown binary space inventory."""
from collections import Counter
from pathlib import Path
from itertools import chain,product
from math import gcd
import sys,re,hashlib,json,random
if not __debug__: raise RuntimeError("Enable assertions")
if len(sys.argv)!=3: raise SystemExit("spacer.py COPIALE GERMAN")
cop49raw=Path(sys.argv[1]).read_bytes()
cop53raw=Path(sys.argv[2]).read_bytes()
assert len(cop49raw)==242736 and hashlib.sha256(cop49raw).hexdigest()=='10a1d03ae1c85bf06ef1aa7c7ace604bb45e0011263b80b9a4b2333ec0c9f537'
assert len(cop53raw)==89504 and hashlib.sha256(cop53raw).hexdigest()=='7ed027ae9af45893e68ed3054528e77f92ff97fd4b039930d34b8bc42cb6c4c2'
import re, collections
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
def acceptable(c,d):
 return all(re.fullmatch(r'[a-z]+[.]{0,2}',w)for w in c)and all(x==' 'or x.isalpha()for x in d)
def prepare():
 a,b=paired(cop49raw,cop53raw)
 all_rows=[];groups={'0':[],'1':[]}
 for p in range(1,106):
  assert len(a[p])==len(b[p])
  for j,(c,d)in enumerate(zip(a[p],b[p]),1):
   tokens=c.split()
   all_rows.append([p,j,tokens,d])
   if not acceptable(tokens,d):continue
   X=[tokens.count(x)for x in alphabet]
   groups[str(p%2)].append([p,j,X,d.count(' ')])
 assert len(all_rows)==1769
 counts={x:[sum(z)for z in zip(*(r[2]for r in g))]for x,g in groups.items()}
 first={x:[len(g),len({r[0]for r in g}),fp(g),fp(counts[x])]for x,g in groups.items()}
 return [fp(all_rows),first],{x:[(a,b)for _,_,a,b in g]for x,g in groups.items()},counts
def metrics(data,m):
 b,t=m
 res=[abs(y-b-sum(i*j for i,j in zip(t,x)))for x,y in data]
 return [len(res),sum(u*u for u in res),sum(res),res.count(0),sum(x<=1 for x in res),max(res)]
def fixed(data,t):
 m=[(metrics(data,(b,t))[1],(b,tuple(t)))for b in range(-1,5)]
 best=min(e for e,_ in m)
 return best,[r for e,r in m if e==best]
def quadratics(data,perm):
 # Minimize the continuous residual over the unassigned suffix by
 # symmetric elimination. A zero diagonal implies a zero row for a PSD form.
 mats=[[y,-1]+[-x[i]for i in perm]for x,y in data]
 trans=list(zip(*mats))
 A=[[sum(a*b for a,b in zip(u,v))for v in trans]for u in trans]
 result=[];d=1
 while True:
  result.append((A,d))
  if len(A)==2:break
  t=A[-1][-1]
  assert t>=0
  n=len(A)-1
  if t==0:
   assert not any(A[-1])
   A=[row[:-1]for row in A[:-1]]
   continue
  W=[[t*A[i][j]-A[i][n]*A[j][n]for j in range(n)]for i in range(n)]
  d*=t
  g=gcd(d,*chain.from_iterable(W))
  A=[[w//g for w in row]for row in W]
  d//=g
 return result[::-1]
def lower(mat,params):
 A,d=mat
 assert len(A)==len(params)
 v=sum(i*sum(j*q for j,q in zip(params,row)) for i,row in zip(params,A))
 assert v>=0
 return (v+d-1)//d
def solve(data,width):
 perm=sorted(range(width),key=lambda i:-sum(x[i]**2 for x,y in data))
 mats=quadratics(data,perm)
 assert len(mats)==width+1
 best,_=fixed(data,[1]*width)
 ties=[];pruned=0;evals=0
 def visit(k,bits,bound):
  nonlocal best,ties,pruned,evals
  if bound>best:
   pruned+=1<<(width-k);return
  if k==width:
   assert mats[k][1]==1
   evals+=1
   t=[0]*width
   for j,v in zip(perm,bits[2:]):t[j]=v
   pair=(bits[1],tuple(t))
   assert metrics(data,pair)[1]==bound
   if bound<best:best=bound;ties=[]
   ties.append(pair)
   return
  choices=sorted((lower(mats[k+1],bits+[i]),i)for i in (0,1))
  for x,i in choices:visit(k+1,bits+[i],x)
 for bound,b in sorted((lower(mats[0],[1,b]),b)for b in range(-1,5)):
  visit(0,[1,b],bound)
 assert pruned+evals==6*(1<<width)and ties and len(set(ties))==len(ties)
 return (best,sorted(ties)),[pruned,evals]
def learn(data):
 tables={};rec={};audit={}
 for x,g in data.items():
  auth=[1]*26
  a,audit[x]=solve(g,26)
  b=fixed(g,auth);c=fixed(g,auth[:-1]+[0])
  rec[x]=[];tables[x]=[]
  for val,T in (a,b,c):
   cols=list(zip(*(m for _,m in T)))
   lo=[min(t)for t in cols];hi=[max(t)for t in cols]
   inc=sum(lo);exc=26-sum(hi)
   rec[x].append([val,len(T),fp(T),inc,exc,26-inc-exc,lo[25],hi[25],lo[9],hi[9]])
   tables[x].append(T)
 return [rec,audit],tables
def evaluate(data,counts,tables):
 rows={};passed=True
 for x,T in tables.items():
  y='0' if x=='1' else '1'
  rows[x]=[]
  for mode in T:
   arr=[metrics(data[y],m)for m in mode]
   cols=list(zip(*arr))
   rows[x].append([fp(arr),list(map(min,cols)),list(map(max,cols))])
  free,ref,_=rows[x]
  passed &= len(data[y])>=50 and 10*free[1][3]>=9*len(data[y])and 4*free[2][1]<=ref[1][1]and not any(m[1][25] for m in T[0])
 e0,e1=tables['0'][0],tables['1'][0]
 agree=[sum(i==j for i,j in zip(a,b))for (r,a),(s,b)in product(e0,e1)]
 z=[min(agree),max(agree),sum(p[0]==q[0]for p,q in product(e0,e1)),len(set(e0)&set(e1))]
 group=[]
 for g in (1,0):
  letters=[v for i,v in enumerate(alphabet)if all(counts[k][i]>=20 for k in counts)and all(t[i]==g for _,t in e0+e1)and(g==0 or passed)]
  group.append([len(letters),fp(letters)])
 return [rows,z,int(passed),*group]

def toy():
 rng=random.Random(89611)
 signs=[]
 assert acceptable(['ab','a','a.','x..'],'  über Ein  ')and not acceptable(['A','v'],'  ein ')and not acceptable(['a'],' x! ')
 assert acceptable(['x'],' I ')and not acceptable(['f'],' a* ')
 for w in range(1,8):
  for j in range(11):
   data=[([rng.randrange(4)for _ in range(w)],rng.randrange(13))for _ in range(1+j)]
   if j==3:data=[([0]*w,4)]
   if j==7:data=[([0]*w,0)]+[([i==k for k in range(w)],1)for i in range(w)]
   (best,ties),count=solve(data,w)
   ref=[(sum((sum(i*j for i,j in zip(s,x))+b-y)**2 for x,y in data),(b,s))for b in range(-1,5)for s in product([0,1],repeat=w)]
   b0=min(x for x,_ in ref)
   assert best==b0 and ties==[m for x,m in ref if x==b0]
   signs.append([best,len(ties),fp(ties)])
 data=[([int(i==j)*100 for i in range(26)],100*int(j<25)+2)for j in range(26)]
 groups={k:data for k in '01'}
 freqs={k:[100]*26 for k in '01'}
 rec,T=learn(groups)
 assert rec[0]['0'][0][:2]==[0,1]and evaluate(groups,freqs,T)[2]==0
 twice={k:data*2 for k in '01'}
 assert evaluate(twice,freqs,T)[2:4]==[1,[25,fp(list(alphabet[:-1]))]]
 return [len(signs),fp(signs),fp(rec)]
if __name__=='__main__':
 inp,data,counts=prepare()
 setup=[inp,toy()]
 assert fp(setup)=='4da6de36162523dee535128e46928f053e13c53285286b9a6a783047ce7ebe24'
 fit,tables=learn(data)
 assert fp(fit)=='c4ec65e6ba4fb027a9304958595016a62d3e843c62703b0a8b58850caa65b549'
 check,r=learn(data)
 assert check==fit and r==tables
 held=evaluate(data,counts,r)
 assert fp(held)=='92ae50311da45058189cd7051dad6896fc93750ab0e212117ef1a9e1c92c2aa6'
 print(stable(setup)+stable(fit)+stable(held),end='')

"""C54-R: all anchors from the published space class."""
from pathlib import Path
import json, re, hashlib, sys, math
from collections import Counter, defaultdict
from itertools import product
if not __debug__:
    raise RuntimeError('Checks require Python without -O')
if len(sys.argv) != 2:
    raise SystemExit('roles.py COPIALE')
R = Path(sys.argv[1])

def h5(x):
    return hashlib.sha256(x.encode('ascii') if isinstance(x, str) else x).hexdigest()

def stable(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=True, separators=(',', ':')) + '\n'
import itertools, string
def fp(x):return h5(stable(x))
def stage_cop(b,lower):
 assert len(b)==242736 and h5(b)=='10a1d03ae1c85bf06ef1aa7c7ace604bb45e0011263b80b9a4b2333ec0c9f537'
 runs=[];pages=[]
 for line in b.decode('utf-8-sig').splitlines():
  t=line.strip()
  name=re.fullmatch(r'##\s*PAGE\s+(\d+)',t)
  if name:
   pages.append(int(name[1]))
   continue
  if t.startswith('#')or not t:continue
  y=[]
  for tok in (t.lower()if lower else t).split()+['']:
   if tok==':'or re.fullmatch('[a-z]+[.]{0,2}',tok):
    y.append(tok)
   elif y:
    runs.append([pages[-1],y]);y=[]
 assert pages==list(range(1,106)),(len(pages),pages)
 return runs

def census(rows):
 total=Counter();nei=Counter();ctx=defaultdict(lambda:[Counter(),Counter()])
 for j,r in rows:
  for a,b,c in zip(r,r[1:],r[2:]):
   total[b]+=1;nei[a]+=1;nei[c]+=1
   ctx[b][0][a]+=1;ctx[b][1][c]+=1
 return total,nei,ctx
def collapse(ctx,M,targets,total):
 out=[]
 for t in targets:
  both=[]
  for q in ctx[t]:
   row=[q[k]for k in M]
   row.append(sum(q.values())-sum(row))
   assert sum(row)==total[t] and row[-1]>=0
   both.append(row)
  out.append(both)
 return out
def Dodd(n,memo):
 if n not in memo:
  def mul(l,r):
   if r-l<40:return math.prod(range(2*l+1,2*r+1,2))
   h=(l+r)//2
   return mul(l,h)*mul(h,r)
  i=memo['_']
  while i+512<=n:
   memo[i+512]=memo[i]*mul(i,i+512);i+=512
  memo['_']=i
  w=n//512*512
  memo[n]=memo[w]*mul(w,n)
 return memo[n]
def plus49(a,b):
 assert len(a)==len(b)
 return [x+y for x,y in zip(a,b)]
def D49(a,memo):
 assert len(a)==17
 return math.prod(Dodd(k,memo)for k in a)*Dodd(8,memo),Dodd(sum(a)+8,memo)
def odds49(a,b,memo):
 p,q=D49(plus49(a,b),memo)
 r,s=D49(a,memo);t,u=D49(b,memo)
 return p*s*u,q*r*t
def fl49(n,d):
 assert n>0 and d>0
 k=n.bit_length()-d.bit_length()
 return k-int((n<<max(-k,0))<(d<<max(k,0)))
def qualifies49(L,R):
 return int(L>=0 and R>=0 and L+R>=5)
def judge49(n):
 a,b,c,d,e,f=n
 return a>0 and b>=10 and 5*c>=4*a and 2*c>=b and 5*f>=4*d and 2*f>=e
def delta49(u,v,x,y,memo):
 a,b=odds49(plus49(u,x),plus49(v,y),memo)
 c,d=odds49(u,v,memo)
 return fl49(a*d,b*c)
def cos51(a,b):
 num=sum(x*y for x,y in zip(a,b))**2
 denom=sum(x*x for x in a)*sum(x*x for x in b)
 assert len(a)==len(b) and denom>0 and 0<=num<=denom
 h=math.gcd(num,denom)
 return num//h,denom//h
def summary51(sel,truth,wt):
 n=sum(sel);v=sum(w for w,s in zip(wt,sel)if s)
 if truth is None:return [n,-1,-1,v,-1,-1]
 assert len(sel)==len(truth)==len(wt)
 tp=[s*g for s,g in zip(sel,truth)]
 return [n,sum(truth),sum(tp),v,sum(w*g for w,g in zip(wt,truth)),sum(w*g for w,g in zip(wt,tp))]
def prepare54():
 raw=R.read_bytes()
 prior=[["914af78060bf7f0015d9e3d7593ee171e5195209d40fb235e6f1ef803cd17749","276e4a7f35bd7cd4e16bf263d6742451e3c82dc05cb2ad7d9e2dcbe4abcbf6b2","8ae76472a99b7d5138e61573e48b35709832e42148dfb6960956b3cab09ac7b4","6d5671b7b1738f7aa65505b1f87a8c2e0d770cc7420ded45f5b4512792697862"],["9f9438b1ba132dfb7f79794ca0e503687be48acd812265fad6fbc51ccb04df24","276e4a7f35bd7cd4e16bf263d6742451e3c82dc05cb2ad7d9e2dcbe4abcbf6b2","6bda69950cbcfbd5bbf387a8f2e8fa149bf50f5ea9f53b6ec6466e2b0d925e78","d23c9ef6e69a017f068003856cccc18f2df2a0d33149e239620a2698f47f5141"]]
 pre={};train={};held={}
 for name in 'RL':
  rows=stage_cop(raw,name=='L')
  parts=[[r for r in rows if r[0]%2==p]for p in (0,1)]
  counts=list(map(census,parts))
  allcols=sorted({c for _,seq in rows for c in seq})
  for x in (0,1):
   e=name+str(x)
   (f,u,a),(g,_,b)=counts[x],counts[1-x]
   K=sorted((c for c in f if f[c]>=60 and g[c]>=30),key=lambda c:(-f[c],c))
   T=sorted(u,key=lambda c:(-u[c],c))[:16]
   A=collapse(a,T,K,f);B=collapse(b,T,K,g)
   V,W=[[[ct[s]for ct in table[c]for s in allcols]for c in K]for table in [a,b]]
   for vec,number in [(V,f),(W,g)]:
    for k,r in zip(K,vec):
     n=len(allcols)
     assert sum(r[:n])==sum(r[n:])==number[k]
   pre[e]=list(map(fp,(parts[x],parts[1-x],K,T,allcols,A,B,V,W)))
   if name=='L':assert list(map(fp,(K,allcols,V,W)))==prior[x]
   train[e]=A,V
   held[e]=K,B,W
 return pre,train,held

def matrix54(A,V,B=None,W=None):
 memo={0:1,'_':0}
 out=[]
 for i,j in itertools.combinations(range(len(V)),2):
  if W is None:
   q=[fl49(*odds49(m,n,memo))for m,n in zip(A[i],A[j])]
   z=cos51(V[i],V[j])
  else:
   q=[delta49(*v,memo)for v in zip(A[i],A[j],B[i],B[j])]
   z=cos51(W[i],W[j])
  out.append([i,j,*q,*z])
 assert len(out)*2==len(V)*(len(V)-1)
 return out
def learn54(train):
 m={e:matrix54(*t)for e,t in train.items()}
 return {e:fp(t)for e,t in m.items()},m
def votes54(train,test):
 scores={}
 for a,b in zip(train,test):
  i,j,l,r,u,v=a
  k,h,x,y,t,z=b
  assert i==k and j==h and i<j
  s=qualifies49(l,r)
  p=int(100*u>=81*v)
  scores[i,j]=scores[j,i]=((s,s*int(x+y>0)),(p,p*int(100*t>=81*z)))
 return scores

def tally54(K,weight,scores,J,method):
 valid=set(string.ascii_lowercase)-set('dgjzf')
 valid.update(['ds','ft','gs','longs','zs'])
 if J:valid.add('f')
 assert len(valid)==26+int(J)
 rows=[]
 for i,c in enumerate(K):
  if c not in valid:continue
  other=[j for j,k in enumerate(K)if i!=j and (J or k!='f')]
  truth=[int(K[j]in valid)for j in other]
  counts=[weight[j]for j in other]
  train,held=[summary51([scores[i,j][method][n]for j in other],truth,counts)for n in (0,1)]
  rows.append([train,held,int(judge49(held)and (method==0 or judge49(train)))])
 assert rows and len(rows)==len(valid&set(K))
 def fields(pos,agg):return list(map(agg,zip(*(r[pos]for r in rows))))
 return [fp(rows),len(rows),sum(r[2]for r in rows),fields(0,sum),fields(1,sum),fields(1,min),fields(1,max)]
def score54(train,held,tables):
 out={}
 for e,(K,B,W)in held.items():
  v=matrix54(*train[e],B,W)
  P=votes54(tables[e],v)
  wt=[sum(row[0])for row in B]
  out[e]=[fp(v)]+[[tally54(K,wt,P,J,m)for m in (0,1)]for J in (False,True)]
 return out

def toy54():
 import random
 from fractions import Fraction
 g=random.Random(1554)
 def dist(a):
  z=Fraction(1);d=17
  for v in a:
   for j in range(v):
    z*=Fraction(1+2*j,d)
    d+=2
  return z
 def odds(a,b):
  return dist(plus49(a,b))/(dist(a)*dist(b))
 def check(z,n):
  assert 2**n*z.denominator<=z.numerator if n>=0 else z.numerator*2**(-n)>=z.denominator
  assert Fraction(2)**n<=z<Fraction(2)**(n+1)
 memo={0:1,'_':0}
 rows=[]
 for k in range(65):
  a,b,c,d=[[g.randrange(4)for j in range(17)]for r in range(4)]
  u,v=odds49(a,b,memo)
  z=odds(a,b)
  assert Fraction(u,v)==z
  p=fl49(u,v)
  r=delta49(a,b,c,d,memo)
  check(z,p);check(odds(plus49(a,c),plus49(b,d))/z,r)
  rows.append([p,r])
 tokens='a B f d x. A b # q'
 def cut(line):return re.findall(r'(?<!\S)(?:[a-z]+[.]{0,2}|:)(?!\S)',line)
 assert len(cut(tokens))==6 and len(cut(tokens.lower()))==8
 runs=[[0,['a','b','d','f']],[1,['b','b','f']],[1,['x']]]
 t,nei,C=census(runs)
 assert t=={'b':2,'d':1}and collapse(C,['b'],['b'],t)==[[[1,1],[0,2]]]
 assert cos51([1,0],[0,2])==(0,1)
 K=list('abcehiklmno')+['longs','f','d','z','hd']
 h=len(K)
 T=[[i,j,2,3,81,100] for i,j in itertools.combinations(range(h),2)]
 P=votes54(T,[[i,j,0,1,81,100]for i,j,*q in T])
 a=tally54(K,[1]*h,P,False,0);b=tally54(K,[1]*h,P,True,1)
 assert a[1:3]==[12,0]and b[1:3]==[13,13]
 assert a[4][2]==12*11 and b[4][2]==13*12
 return [fp(rows),a[0],b[0]]

if __name__=='__main__':
 pre,train,held=prepare54()
 pos=[pre,toy54()]
 assert fp(pos)=='d4738f01b60b50380b683c58dda67c538ed9c3089396644079be1fd5ed52a135'
 scores,m=learn54(train)
 assert fp(scores)=='49dd7a085c1fe639f46c18c836012c80e6863d188d4e1a4a538a3d7bcb4cd88f'
 replay,v=learn54(train)
 assert replay==scores and m==v
 final=score54(train,held,v)
 assert fp(final)=='c67158e76da09c98955e94ec4a0e65492d4f7cf04deb4bb476f1f5c6f5e3ce6a'
 print(stable(pos)+stable(scores)+stable(final),end='')

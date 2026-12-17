"""Checks the sibling dependency before loading its private-aggregate replay. Offline only."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
import re,bisect,hashlib,importlib.util,json,math,random,sys
assert __debug__
src=Path(__file__).resolve().parents[1]/"c120-adjudication/adjudicate.py"
assert hashlib.sha256(src.read_bytes()).hexdigest()=="db120d53c9e04ad1d017a1d7cac59e543f5d31cc1cec1f65902072d1fd66445c"
spec=importlib.util.spec_from_file_location("_verified122",src)
prev=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prev)
fp=prev.fp
ser=prev.ser
tags=prev.tags
pre120=prev.pre120
fit120=prev.fit120
paper120=prev.paper120
anchors120=prev.anchors120
response120=prev.response120
cc120=prev.cc120
prob120=prev.prob120
sides120=prev.sides120
score120=prev.score120
from fractions import Fraction
def pre122(r):
 tasks,p=pre120(r);guess,f=fit120(tasks)
 q=[fp(p),fp(f)]
 assert q==['83524cc18e1df0990c41a41269f3278d57f673a2df19e7e724334f796cb39770','d1127537f01ef6a06005dede061b94b83e67b06eb2732d0e2610f19770b4ccf1']
 return (tasks,guess),q
def letters122(a,b):
 assert len(a)==len(b)>=2
 x,=((u,v)for u,v in zip(a,b)if u!=v)
 return x
def teacher122(rows,qs,parity):
 assert all(paper120(x[0])%2==parity for x in qs)
 index,_=anchors120([z for z in rows if paper120(z[0])%2==parity])
 T=defaultdict(lambda:[0,0]);tot=[0,0]
 for f,k,l,r,a,b in qs:
  y=response120(index,(f,k,l,r),a,b)
  if y<2:
   T[letters122(a,b)][y]+=1
   tot[y]+=1
 assert [sum(v[j]for v in T.values())for j in (0,1)]==tot
 return tuple(tot),dict(T)
def comb122(n,d,g,t):
 assert min(n,d,g[0],g[1],t[0],t[1])>0
 h,i=g;a,b=t
 def call(A,B):return 2 if A==B else int(A<B)
 return [call(n,d),call(h,i),call(a,b),call(h*n,i*d),call(a*n,b*d),call(a**4*n,b**4*d)]
def infer122(hist,pair,queries):
 total,T=pair
 g=[i+1 for i in total];model=cc120(hist);Y=[]
 for a,b in queries:
  k=letters122(a,b);t=[x+1 for x in T.get(k,total)]
  p,q=prob120(a,model);r,s=prob120(b,model)
  Y.append(comb122(p*s,q*r,g,t)+[int(k in T),int(not(hist[a]or hist[b]))])
 return Y
def train122(r,data):
 W=sides120(r);tasks,guesses=data
 fits={};models={}
 for key,(hist,qs) in sorted(tasks.items()):
  held,=set(W)-set(key[:2]);x=int(key[2])
  assert all(paper120(z[0])%2!=x for z in qs)
  trainer=tasks[key[:2]+str(1-x)][1]
  total,T=teacher122(W[held],trainer,x)
  queries=[row[4:]for row in qs]
  yp=infer122(hist,(total,T),queries)
  assert all((v[0],v[7])==(u[0],u[3]) for v,u in zip(yp,guesses[key],strict=True))
  models[key]=yp
  fits[key]=[*total,len(T),fp(sorted([a,b,x,y]for (a,b),(x,y)in T.items())),fp(yp)]
 return models,fits
def gap122(X):
 G=Counter()
 for k,d in X:G[k]+=d
 p=sum(a>0 for a in G.values());m=sum(a!=0 for a in G.values())
 num=sum(math.comb(m,i)for i in range(p,m+1))
 total=sum(G.values())
 return [total,p,m,num,1<<m,total-max(G.values(),default=0),fp(sorted(G.items()))]
def summary122(rows):
 points=[[0]*3 for i in range(6)];Y=[]
 for number,p,y in rows:
  assert y<=1
  pay=[]
  for z,j in zip(points,p[:6],strict=True):
   v=2 if j==2 else int(y!=j)
   z[v]+=1;pay.append([1,-1,0][v])
  Y.append((number,pay))
 n=len(rows);a=sum(t[2]==0 for t in rows);b=n-a
 comps=[]
 for i,j in ((4,0),(4,1),(4,2),(4,3),(2,1)):
  q=gap122((num,p[i]-p[j]) for num,p in Y)
  assert q[0]==points[i][0]-points[i][1]-points[j][0]+points[j][1]
  comps.append(q)
 B=[n>=100,points[4][0]-points[4][1]>abs(a-b),
    all(z[0]>0 and z[5]>0 for z in comps[:4]),all(200*z[3]<=z[4] for z in comps[:4])]
 return [n,a,b,points,comps,B]
def score122(raw,data,models):
 tasks,old=data
 prior=score120(raw,tasks,old)
 assert fp(prior)=='588e692c1e0ea277c99bb5a3becdacc2e018ea8d9d1e58d94e59295e87ff2777'
 W=sides120(raw)
 out={}
 for k,(_,qs)in tasks.items():
  held,=set(W)-set(k[:2])
  x=int(k[2]);R,_=anchors120([z for z in W[held] if paper120(z[0])%2!=x])
  y=[response120(R,t[:4],*t[4:])for t in qs]
  assert fp(y)==prior[k][1]
  keep=[(paper120(z[0]),p,i)for z,p,i in zip(qs,models[k],y,strict=True)if i<2]
  out[k]=[summary122(z) for z in (keep,[a for a in keep if a[1][6]],[a for a in keep if a[1][7]])]
  for r,c in ((0,0),(2,1)):
   vals=out[k][r]
   assert vals[:3]+[vals[3][0]]==prior[k][2][c][:4]
 return out
def toy122():
 from itertools import product
 def fake(X1,X2):
  rows=[['f1r','1',['x',X1,'y']],['f2v','2',['x',X2,'y']]]
  return rows
 qs=[['f1r','1','x','y','ab','ac']]
 t=teacher122(fake('ab','ac'),qs,1)
 assert t==teacher122(fake('ab','ab'),qs,1)==((1,0),{('b','c'):[1,0]})
 assert teacher122(fake('ac','ac'),qs,1)[0]==(0,1)
 assert letters122('ac','ab')==('c','b')
 tt=((2,3),{('b','c'):[2,0],('c','b'):[0,3]})
 out=infer122(Counter(),tt,[('ab','ac'),('cc','bc'),('ax','dx')])
 assert out==[[2,1,0,1,0,0,1,1],[2,1,1,1,1,1,1,1],[2,1,1,1,1,1,0,1]]
 ct=0
 for n,d,h,i,a,b in product((1,2,3,10**41,10**41+1),repeat=6):
  z=comb122(n,d,(h,i),(a,b))
  v=Fraction(n,d);r=Fraction(h,i);t=Fraction(a,b)
  assert z==[2 if q==1 else int(q<1)for q in (v,r,t,r*v,t*v,t**4*v)]
  ct+=1
 s=summary122([(1,out[0],0),(1,out[0],1),(2,out[0],0),(5,out[1],1)])
 assert s[4][0][:6]==[2,2,2,1,4,1]and s[4][1][:6]==[2,1,1,1,2,0]
 assert gap122([])==[0,0,0,1,1,0,fp([])]
 rng=random.Random(122)
 for j in range(100):
  z=[(rng.randrange(9),rng.randrange(-2,3))for i in range(j)]
  q=gap122(z)
  g={k:sum(v for n,v in z if n==k)for k,v in z}
  signs=[v>0 for v in g.values()if v]
  upper=sum(sum(bits)>=sum(signs)for bits in product((0,1),repeat=len(signs)))
  m=min((sum(v for n,v in z if n!=k)for k in g),default=0)
  assert q[3:6]==[upper,2**len(signs),m]
 return [ct,len(out),100]

def audit122(pre,p,s):
 assert pre==['83524cc18e1df0990c41a41269f3278d57f673a2df19e7e724334f796cb39770','d1127537f01ef6a06005dede061b94b83e67b06eb2732d0e2610f19770b4ccf1']
 assert set(p)==set(s)=={ab+x for ab in ('ZI','ZR','IR')for x in '01'}
 for k,rows in s.items():
  assert len(rows)==3 and len(p[k])==5 and min(p[k][:3])>=0
  assert p[k][:2]==s[k[:2]+str(1-int(k[2]))][0][1:3]
  assert max(rows[1][0],rows[2][0])<=rows[0][0]
  for n,a,b,t,z,flags in rows:
   assert n==a+b and all(sum(q)==n for q in t)and len(t)==6
   for (i,j),(g,u,v,nm,den,r,sha) in zip(((4,0),(4,1),(4,2),(4,3),(2,1)),z,strict=True):
    assert g==t[i][0]-t[i][1]-t[j][0]+t[j][1]
    assert len(sha)==64 and 0<=u<=v<=n and den==1<<v
    assert nm==sum(math.comb(v,h)for h in range(u,v+1))
   assert flags==[n>=100,t[4][0]-t[4][1]>abs(a-b), all(h[0]>0 and h[5]>0 for h in z[:4]),all(200*h[3]<=h[4]for h in z[:4])]
def main():
 assert toy122()==[15625,3,100]
 if sys.argv[1:]==['--toys']:
  print('All two-source teacher and tie checks passed.');return
 p,t,s=map(json.loads,Path(__file__).with_name('expected.jsonl').read_bytes().splitlines())
 audit122(p,t,s)
 if sys.argv[1:]==['--aggregates']:
  print('Aggregate checks passed.');return
 assert len(sys.argv)==2,'argument: IVTFF_DIR, --toys or --aggregates'
 raw={v:(Path(sys.argv[1])/name).read_bytes()for v,name in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 a,p0=pre122(raw)
 assert p==p0 and pre122(raw)==(a,p)
 pr,t0=train122(raw,a)
 assert t==t0 and pre122(raw)==(a,p)
 assert train122(raw,a)==(pr,t)
 assert score122(raw,a,pr)==s
 print('All teacher, prediction and response comparisons passed.')
if __name__=='__main__':main()

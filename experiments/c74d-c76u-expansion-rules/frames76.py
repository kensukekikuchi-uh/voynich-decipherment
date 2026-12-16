
def rule71(a,s):
 u=[(j,t)for j,t in enumerate(a)if t in s]
 if len(u)!=1:return
 j,x=u[0]
 return (x,a[:j],a[j+1:])
def middle71(rule,e):
 x,u,v=rule
 if not e.startswith(u) or not e.endswith(v) or len(e)<len(u)+len(v) or e==u+x+v:return
 return e[len(u):len(e)-len(v)]
def strict71(rule,e):
 y=middle71(rule,e)
 if not y or len(y)>4 or rule[0]in y:return
 return y

def frames76(V):
 F=defaultdict(set)
 for w in V:
  for i in range(len(w)):
   for j in range(i+1,min(len(w),i+4)+1):
    if len(w)-j+i>=3:F[w[i:j]].add((w[:i],w[j:]))
 return F

def data76(V):
 F=frames76(V)
 N=len(set().union(*F.values()))
 z=discover(V);key=pick71(z)
 cuts=[q for q in z if q[0]in key]
 vals=[[x,y,len(F[x]),len(F[y]),len(F[x]&F[y])]for x,y,*_ in cuts]
 assert all(q[2]==r[4]and q[:2]==r[:2]for q,r in zip(cuts,vals,strict=True))
 shape=fp([[x,sorted(U)]for x,U in sorted(F.items())])
 return [len(V),N,len(F),shape,len(key),len(vals),fp(vals)],(N,key,cuts,vals)

def pre76(split):
 inputs={};info={}
 for label,(V,idx) in split.items():inputs[label],info[label]=data76(V)
 return inputs,info

def comb76(n,k):return 0 if k>n or k<0 else math.comb(n,k)

# Count the complement. Choose the smaller set given the larger.
def upper76(N,a,b,m):
 a,b=sorted((a,b))
 N0=math.comb(N,a)
 if not m:return Fraction(1)
 if m>min(a,b):return Fraction(0)
 i=max(a+b-N,0)
 rest=0;weight=math.comb(b,i)*math.comb(N-b,a-i)
 while i<m:
  rest+=weight
  p=weight*(b-i)*(a-i);d=(i+1)*(N-b-a+i+1)
  weight,r=divmod(p,d)
  assert r==0
  i+=1
 return Fraction(N0-rest,N0)

def top76(scores):
 n=0;winner=None
 for y,q in scores:
  if winner is None or q>best:winner=y;best=q;n=1
  elif q==best:n+=1;winner=min(winner,y)
 return winner,n>1

def learn76(info,idx):
 N,key,cuts,vals=info
 evidence=[];by=defaultdict(list)
 for row,z in zip(cuts,vals,strict=True):
  x,y,m,h,k,l,r,g=row
  t,u,a,b,m1=z
  assert (x,y,m)==(t,u,m1)
  p=upper76(N,a,b,m)
  assert 0<p<=1
  evidence.append([x,y,str(p.numerator),str(p.denominator)])
  by[x].append((y,[b,m,Fraction(m*m,b),Fraction(m*m,k),-p]))
 tables=[];lut={};ties=[0]*5
 for x,s in sorted(key.items()):
  out=[s]
  for j in range(5):
   z,b=top76([(y,qs[j])for y,qs in by[x]])
   ties[j]+=b
   out.append(z)
  lut[x]=out;tables.append([x,*out])
 pred=[]
 for i,a in idx:
  active=[t for t in a if t in key]
  pred.append([a.replace(active[0],t)for t in lut[active[0]]]if len(active)==1 else[a]*6)
 return [fp(evidence),fp(tables),fp(pred),ties],pred

def fit76(per,split):
 fit={};pred={}
 for w,(V,idx) in split.items():fit[w],pred[w]=learn76(per[w],idx)
 return fit,pred

def why76(columns,lookup):
 a=[0]*6
 for x,y in columns:
  if (x,y)not in lookup:continue
  _,_,m,h,k,l,r,g=lookup[x,y]
  row=[1,int(m<4),int(l<2),int(r<2),int(k<2*h),int(20*m<h)]
  assert int(not sum(row[1:]))==g
  a=[a0+v for a0,v in zip(a,row)]
 return a

def flags76(rows):
 def check(row):
  _,N,X,C,W,H,J,g,p,z,t,a,b,un,mul,c,w,h=row
  return C>=30 and C>=W and 20*C>=X and J>rows[0][6] and g>0 and p+t>=12 and a*200<=b and c>=10 and c>=w
 base=list(map(check,rows[1:]))
 return base,base[-1]and rows[-1][6]>rows[1][6]

def held76(corpus,split,info,pred,old):
 out={}
 for w,(t,y) in corpus.items():
  V,idx=split[w];N,key,cuts,vals=info[w]
  lut={(x,y):r for r in cuts for x,y in [r[:2]]}
  truth=[(i,c[0],c[1])for i,a in enumerate(y)for p in a for c in p if c and c[0]not in V]
  assert [(i,a)for i,a,e in truth]==idx
  cols=[]
  for i,a,e in truth:
   r=rule71(a,key)
   if r:
    u=strict71(r,e)
    if u:cols.append((r[0],u))
  counts=why76(cols,lut)
  rows=[stats71([(i,a,e,z[j])for(i,a,e),z in zip(truth,pred[w],strict=True)])for j in range(6)]
  assert rows[0]==old[w][0][0]
  out[w]=[rows,counts,*flags76(rows)]
 return out

def toys76():
 tests=0;rng=random.Random(76131)
 for N in range(1,10):
  for a,b in itertools.product(range(N+1),repeat=2):
   freq=Counter(sum(i<a for i in p)for p in itertools.combinations(range(N),b))
   for m in range(min(a,b)+2):
    p=Fraction(sum(z for r,z in freq.items()if r>=m),sum(freq.values()))
    assert p==upper76(N,a,b,m)
    tests+=1
 for j in range(48):
  V={''.join(rng.choices('aqxy',k=rng.randrange(1,9)))for z in range(27)}
  V.update(['xaa','xaaa','yaaa','xxaaa','xqaa','xqaaa','a','xyab'])
  F=frames76(V)
  vals={w[i:j]for w in V for i in range(len(w))for j in range(i+1,min(i+4,len(w))+1)}
  brute=defaultdict(set)
  for f in V:
   for t in vals:
    if len(f)-len(t)<3:continue
    for l in range(len(f)+1):
     if f.startswith(t,l):brute[t].add((f[:l],f[l+len(t):]))
  assert F==brute
  assert data76(V)[0][1]==len(set().union(*brute.values()))
 assert top76([('a',7),('b',3),('c',8)])==('c',False)
 assert top76([('ag',7),('b',3),('a',7)])==('a',True)
 assert top76([('ab',2),('a',1),('b',2)])==('ab',True)
 ex=[['x','yz',2,10,2,1,1,0],['x','a',6,121,250,3,7,0],['x','b',4,13,26,2,2,1]]
 assert why76([('x','yz'),('x','yz'),('x','aa'),('x','a'),('x','b')],{tuple(q[:2]):q for q in ex})==[4,2,2,2,2,1]
 return [tests,48,3]

def main76():
 spec=toys76()
 base,corpus=extract71()
 assert fp(base)=='03be3744b7f678e81cd135c622cb30fb74c537e83807f80725ea171fe034c6b5'
 pre,split=index71(corpus)
 assert fp([toys71b(),pre])=='28963dea564d327c4ed19620c1d0c38c5df2620cad4a96f4d93d747978e3c339'
 old,_=train71(split)
 assert fp(old)=='35997ee5ccb6c1aa273c2c1007b11149424469002776679a01e89d097be16f4c'
 status,obj=pre76(split)
 print(dump([spec,status]),end='',flush=True)
 assert fp([spec,status])=='6358f345796ea71a0747f4e9377a09756850d8db08fcdf7f128c8e0a5f5519ac'
 fit,_=fit76(obj,split)
 print(dump(fit),end='',flush=True)
 assert fp(fit)=='9a2cc329087cb6ee8d13400756f19ee737e01876eb7287b210efc25cbd536d9c'
 pre2,split=index71(corpus)
 assert pre==pre2
 old2,prev=train71(split)
 assert old2==old
 status2,obj=pre76(split)
 assert status==status2
 fit2,pred=fit76(obj,split)
 assert fit2==fit
 orig=test71out(corpus,split,old,prev)
 assert fp(orig)=='c3617027c964d93fffe0d45c198742a46df7da7f63dc56ca916602fca3d0bff1'
 print(dump(held76(corpus,split,obj,pred,orig)),end='',flush=True)
main76()

"""C107-A/B/C/D. A table-free lower bound on groups that require multiple tokens."""
from pathlib import Path
from collections import Counter
from itertools import product, combinations
import hashlib,json,sys,re,random
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import maximum_flow, breadth_first_order
assert __debug__
def digest(b):return hashlib.sha256(b).hexdigest()
def ser(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode()
def fp(x):return digest(ser(x))
tags=['ZL','IT','RF']
input99={"IT":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5","RF":"eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2","ZL":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"}
def scan(data):
 allrows=[];qrows=[];addresses=set()
 faces={'f%d%s'%(i,c)for i in range(103,116)if i not in (109,110)for c in 'rv'}|{'f116r'}
 for line in data.splitlines():
  r=re.fullmatch(rb'<(f[0-9]+[rv][0-9]*)[.]([^.,]+),.P0>(.*)',line)
  if not r:continue
  f,k=r[1].decode('ascii'),r[2].decode('ascii')
  assert (f,k)not in addresses
  addresses.add((f,k))
  body=re.sub(rb'<[^>]*>',b'',r[3].replace(b'<->',b'.').replace(b'<~>',b'.'))
  slots=[v.decode('ascii') if re.fullmatch(rb'[a-z]+',v) else None for v in re.split(rb'[.\s]+',body)if v]
  row=[f,k,slots];allrows.append(row)
  if f in faces:
   assert k.isdigit()
   if f!='f116r'or int(k)<=30:qrows.append(row)
 return allrows,qrows
def prepare(raw):
 words={};pre={}
 for v in tags:
  assert digest(raw[v])==input99[v]
  for tag,rows in zip('WQ',scan(raw[v])):
   key=v+tag
   n=sum(len(r[2])for r in rows)
   f=Counter(w for _,_,ws in rows for w in ws if w is not None)
   hist=sorted(f.items());words[key]=hist
   pre[key]=[len(rows),n,sum(f.values()),len(f),sum(len(w)*z for w,z in hist),fp(rows),fp(hist)]
 return words,pre
def makegraph(hist):
 prefixes={};suffixes={};a=[];b=[];ids=[]
 for j,(w,n) in enumerate(hist):
  assert w and n>0
  for k in range(len(w)+1):
   a.append(prefixes.setdefault(w[:k],len(prefixes)))
   b.append(suffixes.setdefault(w[k:],len(suffixes)))
   ids.append(j)
 b=np.asarray(b,dtype=np.int64)+len(prefixes)
 return np.array(a,dtype=np.int64),b,np.array(ids,dtype=np.int64)
def core(left,right,weight,sel,t):
 # Synchronous weighted peeling; only sums of nonnegative small integers.
 if t==0:return sel
 while len(sel):
  p=left[sel];q=right[sel];w=weight[sel]
  d=np.zeros(max(p.max(),q.max())+1,dtype=np.int64)
  np.add.at(d,p,w);np.add.at(d,q,w)
  keep=(d[p]>t)&(d[q]>t)
  if np.all(keep):break
  sel=sel[keep]
 return sel
def deficit(p,q,w,t):
 # A separate source vertex for each split; it can pay either endpoint.
 # Verify a feasible integer flow plus a cut of exactly the same value.
 m=len(w);total=int(w.sum());assert total<2**30
 if m==0:return 0
 if not t:return total  # zero flow, sink cut of capacity zero
 v,ids=np.unique(np.concatenate([p,q]),return_inverse=True)
 target=m+1+len(v);shape=(target+1,target+1)
 left=np.arange(1,m+1);right=np.arange(m+1,target)
 rows=np.concatenate([left*0,left,left,right])
 cols=np.concatenate([left,ids+m+1,right*0+target])
 cap=np.concatenate([w,w,w,right*0+t])
 graph=coo_matrix((cap.astype(np.int32),(rows,cols)),shape=shape).tocsr()
 ans=maximum_flow(graph,0,target,method='dinic')
 value=int(ans.flow_value);f=ans.flow
 assert (f+f.T).nnz==0
 sums=np.asarray(f.sum(axis=1)).reshape(-1)
 assert sums[0]==value and sums[-1]==-value and not np.any(sums[1:-1])
 spare=graph-f;spare.eliminate_zeros()
 assert np.all(spare.data>0)
 mask=np.zeros(target+1,dtype=bool)
 mask[breadth_first_order(spare,0,directed=True,return_predecessors=False)]=True
 assert mask[0]and not mask[target]
 assert int(cap[mask[rows]&~mask[cols]].sum())==value
 return total-value
def one_series(hist,budget,m,graph=None):
 left,right,ids=makegraph(hist)if graph is None else graph
 mu=np.array([min(z,m) for w,z in hist],dtype=np.int64)
 h=int(mu.sum());weight=mu[ids];sel=np.arange(len(ids))
 mx=max(0,(h-budget*m-1)//(2*budget));rows=[];best_u=0
 for t in range(mx+1):
  sel=core(left,right,weight,sel,t)
  p=left[sel];q=right[sel];w=weight[sel]
  nw=int(w.sum());uw=int(mu[np.unique(ids[sel])].sum());delta=deficit(p,q,w,t)
  assert 0<=delta<=nw and 0<=uw<=nw
  z=h-budget*(m+2*t)
  value=max(0,z-min(uw,delta));best_u=max(best_u,z-uw)
  rows.append([t,len(np.unique(p)),len(np.unique(q)),len(sel),nw,uw,delta,value])
 best=max(rows,key=lambda r:r[-1])
 return [m,h,mx,fp(rows),best[-1],best[0],best,best_u],rows
def solve(hist,n,b=156):
 graph=makegraph(hist)
 table=[one_series(hist,b,m,graph)[0]for m in (1,2,4,8)]
 low=max(u[4]for u in table)
 assert 0<=low<=sum(u for s,u in hist)<=n
 return [table,low,[100*low>r*(n+low)for r in (0,3,5,10)]]
def run(words,pre):return {k:solve(hist,pre[k][1]) for k,hist in words.items()}
def toy107():
 v=b'<f103r.2,+P0>a.bc,d.<->xyz? a<~>b<x>c\n<f103r.3,+Pc>abc\n<f116r.30,+P0>t.x\n<f116r.31,+P0>?a\n<f116v.1,+P0>123\n'
 allrows,Q=scan(v)
 assert len(allrows)==4 and Q==[['f103r','2',['a',None,None,'a','bc']],['f116r','30',['t','x']]]
 def groups(vals,k):
  return [set(q)for l in range(min(len(vals),k)+1)for q in combinations(vals,l)]
 def enumerate_dictionary(hist,b):
  prefixes=sorted({w[:k]for w,v in hist for k in range(len(w)+1)})
  suffixes=sorted({w[k:]for w,v in hist for k in range(len(w)+1)})
  best=sum(v for w,v in hist)
  for P,S in product(groups(prefixes,b),groups(suffixes,b)):
   terms={p+s for p,s in product(P,S)}
   # Optimal free U after P and S: pay for the b most frequent misses.
   f=sorted((v for w,v in hist if w not in terms),reverse=True)
   best=min(best,sum(f[b:]))
  return best
 def brute_cut(edges,t):
  # Try all subsets of endpoint vertices, after eliminating edge nodes.
  nodes=sorted({x for p,q,z in edges for x in (p,q)})
  allcap=sum(z for p,q,z in edges)
  candidates=[]
  for m in range(1<<len(nodes)):
   paid={v for j,v in enumerate(nodes)if (m>>j)&1}
   candidates.append(sum(z for p,q,z in edges if p in paid and q in paid)-t*len(paid))
  return max(candidates)
 rng=random.Random(127)
 positive=False
 for trial in range(28):
  keys=rng.sample(['a','b','aa','ab','ba','bb'],rng.randrange(3,7))
  hist=sorted((s,rng.randint(1,3)) for s in keys)
  b=1+trial%2;exact=enumerate_dictionary(hist,b);cap=solve(hist,sum(p for w,p in hist),b)[1]
  assert cap<=exact
  positive|=cap>0
  m=rng.choice([1,2,4])
  p,q,ids=makegraph(hist);v=np.array([min(r,m)for w,r in hist])[ids]
  for row in one_series(hist,b,m)[1]:
   k=row[0];edges=list(zip(p.tolist(),q.tolist(),v.tolist()))
   assert row[6]==brute_cut(edges,k)
   while edges:
    z=Counter()
    for a,y,h in edges:z[a]+=h;z[y]+=h
    low=next((a for a in z if z[a]<=k),None)
    if low is None:break
    edges=[x for x in edges if low not in x[:2]]
   assert len(edges)==row[3] and sum(w for a,y,w in edges)==row[4]
 assert positive
 # Independent, potentially overlapping U/P/S; optional concatenation.
 for _ in range(60):
  state=[{'a','bb'},{'ab',''},{'x','ba'}]
  dic=sorted(state[0]|{p+s for p,s in product(*state[1:])})
  msg=[rng.choice(dic)for _ in range(28)]
  target=[msg[0]];removed=0
  for v in msg[1:]:
   if rng.randrange(5):target.append(v)
   else:removed+=1;target[-1]+=v
  assert solve(sorted(Counter(target).items()),len(target),2)[1]<=removed
 return True

# C107-B: a single unit of credit per observed type (weighted or not).
from scipy.optimize import linprog
from scipy.sparse import csc_matrix
def incidence(hist):
 edge=[(w,k,w[:k],w[k:],n)for w,n in hist for k in range(len(w)+1)]
 pp=sorted(set(x[2]for x in edge));ss=sorted(set(x[3]for x in edge))
 def lookup(items):return {v:i for i,v in enumerate(items)}
 wp=lookup([w for w,n in hist]);pi=lookup(pp);si=lookup(ss)
 q=np.asarray([wp[r[0]]for r in edge],dtype=np.int64)
 i=np.asarray([pi[r[2]]for r in edge],dtype=np.int64)
 j=np.asarray([si[r[3]]for r in edge],dtype=np.int64)
 return [len(hist),len(pp),len(ss),len(edge),fp(edge)],(q,i,j)
def prepareB(raw):
 words,old=prepare(raw)
 assert fp(old)=='0628ea188255067b2b49663f90ddb6325551da689e8708ee8430c0b78c515bcc'
 checks={k:incidence(v)[0]for k,v in words.items()if k.endswith('W')}
 return words,old,[fp(old),checks]
def formulate(shape,inc):
 q,i,j=inc
 w,p,s,e=shape[:4]
 first=np.arange(w);a=np.arange(e);b=np.arange(p);d=np.arange(s)
 # columns U, X, P, S. Rows cap per group, split-left, split-right, budgets.
 r=np.concatenate([first,q,w+a,w+a,w+e+a,w+e+a,w+2*e+0*first,w+2*e+1+0*b,w+2*e+2+0*d])
 c=np.concatenate([first,w+a,w+a,w+e+i,w+a,w+e+p+j,first,w+e+b,w+e+p+d])
 coeff=np.ones(len(r),dtype=np.int8)
 coeff[w+2*e:w+3*e]=-1
 coeff[w+4*e:w+5*e]=-1
 A=coo_matrix((coeff.astype(float),(r,c)),shape=(w+2*e+3,w+e+p+s)).tocsc()
 return A
def trim(units,budget,D):
 left=budget*D;ans=[]
 for u in units:
  z=max(0,min(left,D,round(float(u)*D)));ans.append(z);left-=z
 return ans
def certify(shape,inc,f,caps,primal,prices,D,total,method):
 q,i,j=inc
 w,p,s,e=shape[:4];b0,b1,b2=caps
 assert D>0 and len(f)==w
 u=trim(primal[:w],b0,D)
 l=trim(primal[w+e:w+e+p],b1,D)
 r=trim(primal[w+e+p:],b2,D)
 assert list(map(len,[u,l,r]))==[w,p,s] and sum(u)<=D*b0 and sum(l)<=D*b1 and sum(r)<=D*b2
 a=[min(D*n,max(0,D*n-round(float(t)*D)))for n,t in zip(f,prices[:w])]
 z=[];ls=[0]*p;rs=[0]*s;credits=u[:]
 for h,x,y,t in zip(q.tolist(),i.tolist(),j.tolist(),prices[w:w+e]):
  y0=max(0,min(a[h],round(float(t)*D)));z.append(y0)
  ls[x]+=y0;rs[y]+=a[h]-y0
  credits[h]+=min(l[x],r[y])
 assert len(z)==e and len(a)==w
 assert sum(ls)+sum(rs)==sum(a[h]for h in q.tolist())
 assert all(0<=A<=D*n for A,n in zip(a,f))and all(0<=v<=a[h]for h,v in zip(q.tolist(),z))
 I=sum(a)-b0*max(a)-b1*max(ls)-b2*max(rs)
 J=sum(n*max(0,D-h)for n,h in zip(f,credits))
 assert I<=J
 L=max(0,-((-I)//D))
 return [method,True,D,sum(a),max(a),max(ls),max(rs),I,sum(u),sum(l),sum(r),J,L,[100*L>c*(total+L)for c in (0,3,5,10)],fp([a,z]),fp([u,l,r])]
def solveB(shape,inc,f,caps,A,n,methods=('highs-ipm','highs-ds')):
 w,p,s,e=shape[:4];q,i,j=inc
 y=np.asarray(f,dtype=float)
 rhs=np.concatenate([np.ones(w),np.zeros(2*e),np.array(caps,dtype=float)])
 cost=-np.concatenate([y,y[q],np.zeros(p+s)])
 for method in methods:
  opt=linprog(cost,A_ub=A,b_ub=rhs,method=method,options={
   'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9,
   'ipm_optimality_tolerance':1e-10})
  if not opt.success:continue
  row=certify(shape,inc,f,caps,opt.x,-opt.ineqlin.marginals,10**11,n,method)
  if (row[11]-row[7])*100<=row[2]:return row
 raise RuntimeError('unresolved relaxation interval')
def casesB(words,old):
 assert fp(run(words,old))=='d675f3ee150855226c4a2d939b78c3e9bb6e64b4506ea3fb0c98219db8dcf838'
 out={}
 for tag in tags:
  k=tag+'W';hist=words[k];shape,inc=incidence(hist);A=formulate(shape,inc)
  for code,caps in [('N',[156]*3),('R',[137,138,138])]:
   for mode in 'FT':
    f=[n if mode=='F'else 1 for _,n in hist]
    out[k+code+mode]=solveB(shape,inc,f,caps,A,old[k][1])
 return out
def toy107b():
 def brute(hist,caps):
  def groups(terms,b):
   return [set(z)for k in range(b+1)for z in combinations(sorted(terms),k)]
  P={w[:k] for w,n in hist for k in range(len(w)+1)}
  S={w[k:] for w,n in hist for k in range(len(w)+1)}
  z=sum(n for _,n in hist)
  for p,q in product(groups(P,caps[1]),groups(S,caps[2])):
   ok={i+j for i,j in product(p,q)}
   z=min(z,sum(sorted([n for w,n in hist if w not in ok],reverse=True)[caps[0]:]))
  return z
 rng=random.Random(1677);positive=False;fraction=False
 for h in range(33):
  words=sorted(rng.sample(['a','b','ab','ba','aa','bb','aab','bba'],rng.randint(4,8)))
  hist=[(x,rng.randint(1,5))for x in words]
  shape,inc=incidence(hist);A=formulate(shape,inc)
  caps=[rng.randint(0,2)for k in range(3)]
  row=solveB(shape,inc,[n for w,n in hist],caps,A,sum(n for w,n in hist))
  exact=brute(hist,caps)
  assert row[7]<=row[11]and row[12]<=exact and row[11]<=exact*row[2]+row[2]//100
  positive|=row[12]>0;fraction|=row[7]<(exact-0.5)*row[2]
  # Any rounded arrays give a valid certificate, not just the optimizer.
  for _ in range(3):
   cert=certify(shape,inc,[n for w,n in hist],caps,[rng.uniform(-2,3)for _ in range(A.shape[1])],[rng.uniform(-1,8)for _ in range(A.shape[0])],31,len(hist),'dummy')
   assert cert[12]<=exact
 assert positive and fraction
 assert trim([2.2,-1,0.3,0.75,2.0],2,10)==[10,0,3,7,0]
 return True
def commonL107b(ma,mb,preA):
 assert set(ma)==set(mb)=={v+'W'+h+g for v in ('ZL','IT','RF')for h in 'NR'for g in 'FT'}
 out={}
 for k,r in ma.items():
  N=preA[k[:3]][1];caps=(156,156,156) if k[3]=='N'else(137,138,138)
  s=mb[k]
  for row in (r,s):
   method,ok,D,T,a,p,t,I,U,P,S,J,L,flags,digest1,digest2=row
   assert ok is True and D>0 and T-sum(x*y for x,y in zip(caps,(a,p,t)))==I
   assert all(0<=x<=D*b for x,b in zip((U,P,S),caps))
   assert 0<=(J-I)*100<=D and L==max(0,-(-I//D))
   assert flags==[100*L>d*(N+L)for d in (0,3,5,10)]
  assert r[7]*s[2]<=s[11]*r[2]and s[7]*r[2]<=r[11]*s[2]and r[13]==s[13]
  out[k]=[N,min(r[12],s[12])]
 return out
# C107-C: exact unconditional binomial certificate for independent erasures.
# Integer numerators are big-endian hashed before reduction, denominator 100**n.
def prob107c(n,k):
 assert 0<=k<=n
 tot=100**n
 low=0
 term=97**n
 for j in range(k):
  low+=term
  term,r=divmod((n-j)*3*term,(j+1)*97)
  assert r==0
 return tot-low,tot
def testp107c(a,b):return 200*a<=b
def describe107c(n,k):
 a,b=prob107c(n,k)
 return summary107c(n,k,a,b)
def summary107c(n,k,a,b):
 assert 1<=a<=b==100**n
 # Tighten rough 10-log using integer comparisons.
 j=((a.bit_length()-1)*30103)//100000
 t=10**j
 while a<t:j-=1;t//=10
 while a>=10*t:j+=1;t*=10
 V=(10**11*a)//t
 assert t<=a<10*t and 10**11<=V<10**12 and V*t<=10**11*a<(V+1)*t
 return [n,k,testp107c(a,b),j-2*n,V,hashlib.sha256(a.to_bytes((a.bit_length()+7)//8,'big')).hexdigest()]
def upper107c(N,L,e=0):
 k=max(0,L-2*e)
 return describe107c(N+e+k,k)
def row107c(N,L):
 assert 0<=L<=N
 p=upper107c(N,L);lo=-1;hi=(L+1)//2
 while hi-lo>1:
  e=(lo+hi)//2
  k=L-2*e
  if testp107c(*prob107c(N+e+k,k)):lo=e
  else:hi=e
 prev=upper107c(N,L,lo)if lo>=0 else None
 nxt=upper107c(N,L,hi)
 assert hi==lo+1 and (lo==-1 or prev[2])and not nxt[2] and p[2]==(lo>=0)
 d=max(0,-((3*N-97*L)//191))
 assert 191*d>=97*L-3*N and (not d or 191*(d-1)<97*L-3*N)
 return [N,L,p,d,lo,prev,nxt]
def tails107c(fixed):
 return {k:row107c(n,l) for k,(n,l)in sorted(fixed.items())}
def toy107c():
 import math
 from fractions import Fraction
 for n in range(31):
  probs=[math.comb(n,j)*3**j*97**(n-j)for j in range(n+1)]
  assert sum(probs)==100**n
  for k in range(n+1):
   a,b=prob107c(n,k)
   assert a==sum(probs[k:]) and b==sum(probs)
   u=Fraction(a,b)
   assert Fraction(*prob107c(n+1,k+1))<=u<=Fraction(*prob107c(n+1,k))
   p=describe107c(n,k)
   assert Fraction(10)**p[3]<=u<Fraction(10)**(p[3]+1) and int(u*10**(11-p[3]))==p[4]
   values=[Fraction(*prob107c(n+e+max(0,k-2*e),max(0,k-2*e)))for e in range((k+1)//2+1)]
   assert values==sorted(values)
   assert row107c(n,k)[4]==max([-1]+[e for e,t in enumerate(values)if t<=Fraction(1,200)])
 for x in range(5):
  for y in range(5):
   for deltaN,drop in [(-1,2),(1,1),(0,1)]:
    assert (97*x-3*y)-(97*max(x-drop,0)-3*(y+deltaN))<=191
 for a,b in [(1,200),(5000,1000000),(4999,1000000),(5001,1000000)]:
  assert testp107c(a,b)==(Fraction(a,b)<=Fraction(1,200))
 assert describe107c(0,0)[2:5]==[False,0,100000000000]
 return True
# C107-D: move the same certified masses to other dictionary budgets.
def up107d(a,b):return max(0,-((-a)//b))
def worst107d(N):
 # largest d in [0,N] with upper tail strictly greater than 1/200.
 def rejects(d):return testp107c(*prob107c(N+d,d))
 a=0;b=1
 while b<=N and not rejects(b):a=b;b*=2
 b=min(b,N+1)
 while b-a>1:
  m=(a+b)//2
  if rejects(m):b=m
  else:a=m
 assert not rejects(a)and (b>N or rejects(b))
 return a
def least107d(rows):
 # Each row is (a,b,c,threshold). For each increment total h and
 # first coordinate x eliminate z=h-x-y, intersect integer y intervals.
 def witness(h):
  if h<0:return None
  for x in range(h+1):
   l=0;r=h-x
   for a,b,c,q in rows:
    u=b-c;v=q-a*x-c*(h-x)
    if u>0:l=max(l,-((-v)//u))
    elif u<0:r=min(r,v//u)
    elif v>0:r=-1
    if r<l:break
   if l<=r:
    out=[x,l,h-x-l]
    assert sum(out)==h and min(out)>=0 and all(sum(u*v for u,v in zip(out,t))>=t[3]for t in rows)
    return out
  return None
 solo=[max(up107d(t[3],t[j])for t in rows)for j in range(3)]
 assert all(all(t[j]*n>=t[3]for t in rows)and(n==0 or any(t[j]*(n-1)<t[3]for t in rows))for j,n in enumerate(solo))
 a=-1;b=min(solo)
 while b-a>1:
  m=(a+b)//2
  if witness(m)is not None:b=m
  else:a=m
 y=witness(b);assert y is not None and witness(b-1)is None
 return solo,b,y
def capacity107d(prices,m):
 faces=[(a,b,c,t-m*d) for d,t,a,b,c in prices]
 bound=max(up107d(q,a+b+c)for a,b,c,q in faces)
 assert all(bound*(a+b+c)>=q for a,b,c,q in faces)
 assert not bound or any((bound-1)*(a+b+c)<q for a,b,c,q in faces)
 solo,h,delta=least107d([(a,b,c,q-156*(a+b+c))for a,b,c,q in faces])
 return [m,bound,up107d(bound,26),up107d(bound,23),solo,h,delta]
def transfer107d(preA,ma,mb):
 C=commonL107b(ma,mb,preA)
 out={}
 for v in ('ZLW','ITW','RFW'):
  N=preA[v][1]
  prices=[q[k][2:7]for k in sorted(C)if k[:3]==v for q in (ma,mb)]
  assert len(prices)==8 and all(min(x)>0 for x in prices)
  out[v]=[N,[capacity107d(prices,m)for m in (3*N//97,5*N//95,worst107d(N))]]
 return out
def toys107d():
 from itertools import product
 import random
 rng=random.Random(1814)
 for n in range(32):
  d=worst107d(n)
  assert d==max(x for x in range(n+1)if not testp107c(*prob107c(n+x,x)))
 for k in range(90):
  rows=[(rng.randrange(1,7),rng.randrange(1,7),rng.randrange(1,7),rng.randrange(-10,11))for _ in range(rng.randint(1,6))]
  if k==0:rows=[(2,5,1,7),(3,3,3,8),(1,2,6,9)]
  s,h,u=least107d(rows)
  z=min((sum(v),list(v))for v in product(range(11),repeat=3) if all(sum(x*y for x,y in zip(t,v))>=t[3]for t in rows))
  assert z==(h,u)
  m=rng.randrange(10)
  A=[(1,q+m+156*(a+b+c),a,b,c)for a,b,c,q in rows]
  f=capacity107d(A,m)
  assert f[-3:]==[s,h,u]
 return True

def selftest():
 assert toy107() and toy107b() and toy107c() and toys107d()
def verify_record(b):
 assert digest(b)=='ccba0d9fdfb116c1aa789e01a77ff3cd72a9f88c1b6e655572a010d6af000fea'
 preA,a,preB,mb,md,c,score,frontier=map(json.loads,b.splitlines())
 assert fp(preA)==preB[0]and fp(a)=='d675f3ee150855226c4a2d939b78c3e9bb6e64b4506ea3fb0c98219db8dcf838'
 # Different solvers and scales are allowed, but budgets and overlap are strict.
 assert commonL107b(mb,md,preA)==c
 assert tails107c(c)==score and transfer107d(preA,mb,md)==frontier
 return preA,a,preB,mb,md,c
def main():
 assert len(sys.argv)==2, 'usage: python -I -B necessary.py IVTFF_DIR   (or --aggregates)'
 selftest()
 preA,a,preB,mb,md,c=verify_record(Path(__file__).with_name('expected.jsonl').read_bytes())
 if sys.argv[1]=='--aggregates':
  print('OK: arithmetic, tails, bounds and synthetic checks only; no corpus run')
  return
 raw={v:(Path(sys.argv[1])/f).read_bytes()for v,f in zip(tags,('ZL3b-n.txt','IT2a-n.txt','RF1b-er.txt'))}
 words,pre,edges=prepareB(raw)
 assert pre==preA and edges==preB
 # casesB() reproduces A and checks its complete digest before solving B.
 fresh=casesB(words,pre)
 for old in (mb,md):
  assert commonL107b(fresh,old,pre)==c
  assert all(fresh[k][12:14]==old[k][12:14]for k in fresh)
 print('OK: fixed inputs and max-flow; 12 fresh integer intervals agree with both archived solvers; C and D arithmetic agree')
if __name__=='__main__':main()

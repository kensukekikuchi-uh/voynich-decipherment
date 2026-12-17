"""Finite-sample shape comparisons on the published scale summaries (Chunaev, Table 7)."""
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
import hashlib,json,sys

# [real, fitted mean, fitted SD, topic-reweighted mean, topic-reweighted SD] in millibits/token.
ROWS=[[72,266,3,266,3],[185,484,6,484,5],[276,649,11,651,5],[307,765,11,769,6],
      [323,824,11,830,6],[309,804,9,810,5],[295,671,8,672,5],[255,452,7,453,5]]
def ser(x):return (json.dumps(x,separators=(',',':'))+'\n').encode('ascii')
def fp(x):return hashlib.sha256(ser(x)).hexdigest()
def f(x):return [x.numerator,x.denominator]
def box(row):
 v,a,s,b,t=row
 def band(m,d):
  assert d>=0
  # Doubled units for closed rounding intervals. n=5; population or sample SD.
  span=1+2*(2*d+1)
  return [2*m-span,2*m+span]
 A=band(a,s)
 B=band(b,t)
 return [2*v-1,2*v+1]+A+B+[min(A[0],B[0]),max(A[1],B[1])]

def fit(V,X,intercept):
 # Actual, not doubled, inputs. Find the minimum of the convex loss
 # by constructing its upper hull of affine obstructions (slope, intercept).
 assert len(V)==len(X)>=2
 assert all(0<x<=y for x,y in X) and max(x for x,y in X)>min(y for x,y in X)
 lo=[(-d,a)for (a,b),(c,d) in zip(V,X)] # required intercept >= lo(a) - e
 hi=[(c,-b)for (a,b),(c,d) in zip(V,X)] # required intercept <= e - hi(a)
 lines=[(0,0)]
 if intercept:
  lines.extend((F(p+r,2),F(q+s,2))for (p,q),(r,s)in product(lo,hi))
 else:
  lines.extend(lo+hi)
 peaks={}
 for m,z in lines:peaks[m]=max(z,peaks.get(m,z))
 hull=[]
 for m,z in sorted(peaks.items()):
  while hull:
   k,w,t=hull[-1]
   start=F(w-z,m-k)
   if t is None or start>t:break
   hull.pop()
  hull.append((m,z,start if hull else None))
 assert hull[0][0]<0<hull[-1][0]
 t=next(start for m,z,start in hull if m>=0)
 a=max(F(0),t)
 e=max(m*a+z for m,z in lines)
 # Compute the complete minimizer interval against the unpruned constraints.
 u=max([F(0)]+[F(e-z,m)for m,z in lines if m<0])
 v=min(F(e-z,m)for m,z in lines if m>0)
 assert u==a<=v
 for slope in [u,(u+v)/2,v]:
  active=[m for m,z in lines if m*slope+z==e]
  # A nonnegative active slope rules out improvement to the right.
  # A nonpositive active slope does so to the left, unless already at zero.
  assert max(active)>=0 and (not slope or min(active)<=0)
  l=max(r-slope*y-e for (r,s),(x,y) in zip(V,X))
  h=min(s-slope*x+e for (r,s),(x,y) in zip(V,X))
  assert l<=h and (intercept or l<=0<=h)
  b=(l+h)/2 if intercept else 0
  assert e==max([0]+[max(r-slope*y-b,slope*x+b-s)for (r,s),(x,y) in zip(V,X)])
 return e,u,v

def contrast(i,j):
 v,w,x,y=i[0],i[1],i[-2],i[-1]
 r,s,a,b=j[0],j[1],j[-2],j[-1]
 assert min(v,r,x,a)>0
 rev=[r-w,x-b] if r>w and x>b else [v-s,a-y] if v>s and a>y else []
 L,H,l,h=F(r,w),F(s,v),F(a,y),F(b,x)
 return rev,[f(L),f(H),f(l),f(h),int(L>h)-int(H<l)]

def solve():
 P=[2**i for i in range(1,9)]
 N=[39131//p*p for p in P]
 B=list(map(box,ROWS))
 rev=[];matched=[]
 for i,j in combinations(range(len(B)),2):
  c,k=contrast(B[i],B[j])
  if c:rev.append([P[i],P[j]]+c)
  if N[i]==N[j]:matched.append([P[i],P[j],N[i]]+k)
 def interval(k):return [(F(b[k],2),F(b[k+1],2))for b in B]
 opt=[[f(t)for t in fit(interval(0),interval(k),z)]for k,z in product([2,4,6],[False,True])]
 return [fp(ROWS),N,B,rev,matched,opt]

def toys():
 # Worst possible component at the positive edge of a rounded population-SD box.
 h=F(9,2);m=F(13,2);X=[m+2*h]+[m-h/2]*4
 assert sum(X)==5*m and sum((x-m)**2 for x in X)==5*h*h
 w=box([3,6,4,6,4])
 assert w[:2]==[5,7] and w[3]==2*max(X)==31
 assert 2*(-(m+2*h))==box([3,-6,4,6,4])[2]
 p=[1,2,6,8];q=[4,5,1,3];r=[2,3,3,6]
 assert contrast(p,q)[0]==contrast(q,p)[0]==[2,3] and not contrast(p,r)[0]
 assert contrast(p,q)[1][-1]==1 and contrast(q,p)[1][-1]==-1
 assert contrast(p,p)[1][-1]==0
 X=[(1,1),(3,3)]
 assert fit([(2,4),(2,10)],X,False)==(0,2,F(10,3))
 assert fit([(1,3),(3,5)],X,True)==(0,0,2)
 assert fit([(2,2),(5,5)],X,True)==(0,F(3,2),F(3,2))
 assert fit([(2,2),(5,5)],X,False)==(F(1,4),F(7,4),F(7,4))
 assert fit([(4,4),(3,3)],X,True)==(F(1,2),0,0)
 # Independent direct grid check at every rational breakpoint for point data.
 n=0
 Z=[(1,1),(2,2),(4,4)]
 grid=sorted({F(i,j)for j in range(1,9)for i in range(0,9)})
 for values,shift in product(product(range(1,5),repeat=3),[False,True]):
  U=[(x,x)for x in values]
  loss=[]
  for a in grid:
   residual=[y-a*x for y,(x,_) in zip(values,Z)]
   d=(max(residual)-min(residual))/2 if shift else max(map(abs,residual))
   loss.append(d)
  m=min(loss)
  L=[a for a,d in zip(grid,loss)if d==m]
  assert fit(U,Z,shift)==(m,min(L),max(L))
  n+=1
 return n

def main():
 if not __debug__:raise SystemExit('Assertions required')
 if sys.argv[1:]==['--toys']:
  assert toys()==128
  print('PASS: 128 point-grid tests plus interval, reversal and spread checks')
  return
 if sys.argv[1:]not in (['--aggregates'],['--exact']):raise SystemExit('--toys | --aggregates | --exact')
 raw=Path(__file__).with_name('expected.jsonl').read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='e82bd5c1295e625ad58ff64aeda5fbfb292c1e2a06723cc2f408b48649b82b4e'
 sha,N,B,rev,matched,opt=json.loads(raw)
 assert fp(ROWS)==sha and B==list(map(box,ROWS))
 assert rev==[[4,256,138,6]] and matched[0][:3]==[4,8,39128]
 assert F(*matched[0][3])>F(*matched[0][6]) and matched[1][-1]==0
 e,a,b=map(lambda x:F(*x),opt[-1])
 assert a==b and a>=0 and e==(364-418*a)/4==(-110+634*a)/4
 if sys.argv[1:]==['--exact']:assert ser(solve())==raw
 print('PASS: pooled offset model, lower bound in millibits/token =',e)
if __name__=='__main__':main()

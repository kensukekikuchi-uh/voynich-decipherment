"""N=7 exact outward bounds for log ratios, checked independently with decimal."""
from fractions import Fraction as F
from decimal import Decimal as D,getcontext
from evidence import source
import json,itertools
getcontext().prec=60
def ln(x,n=135):
 # ln x=2*atanh(t), t=(x-1)/(x+1); omitted terms bounded above by first times geometric remainder.
 x=F(x);assert x>=1
 t=(x-1)/(x+1);a=2*sum((t**(2*i+1)/(2*i+1)for i in range(n)),F(0))
 b=a+2*t**(2*n+1)/((2*n+1)*(1-t*t))
 assert b-a<F(1,10**22)
 return a,b
def intervals(base):
 l,u=(F(1),F(1))if base=='e' else ln(int(base))
 z={}
 for df in range(1,8):
  a,b=ln(F(7,df));z[df]=(a/u,b/l)
  x=(D(7)/D(df)).ln()/(D(1)if base=='e'else D(base).ln())
  assert z[df][0]-F(1,10**55)<=F(x)<=z[df][1]+F(1,10**55)
 return z
def check(scores,z):
 tol=F(1,2000);hi=max(scores)+tol
 # DF=7 gives zero. No larger TF can fit any published number at any smaller DF.
 cap=hi//z[6][0] +1
 assert cap*z[6][0]>hi and min(scores)>tol
 possible=[]
 for v in scores:
  yes=[]
  for n in range(1,cap+1):
   for k,(a,b) in z.items():
    if n*b<v-tol or n*a>v+tol:continue
    assert v-tol<=n*a and n*b<=v+tol,'Borderline -- need finer precision'
    yes.append([n,k])
  possible.append(yes)
 l1=sum(s-tol for s in scores)
 sq=sum((s-tol)**2 for s in scores)
 return dict(tf_raw_checked_through=cap,raw_solutions_TF_DF=possible,raw_n_compatible=sum(bool(y)for y in possible),l1_lower=str(l1),l1_lower_float=float(l1),relative_tf_ceiling_float=float(z[1][1]),relative_tf_impossible=l1>z[1][1],final_squared_norm_lower=str(sq),final_squared_norm_float=float(sq),L2_impossible=sq>1)
def main():
 f,rows=source()
 out={}
 for base in ['e','2','10']:
  z=intervals(base)
  out[base]=check([F(s)for s in f.values()],z)
  true=[(1,1),(2,3),(3,5),(4,6)]
  a=check([round(z[j][0]*n,3)for n,j in true],z)
  assert all(list(pair)in sol for pair,sol in zip(true,a['raw_solutions_TF_DF']))
  b=check([round(z[j][0]*n/10,3) for n,j in true],z)
  assert not b['relative_tf_impossible']
  c=check([F('0.600'),F('0.800')],z);assert not c['L2_impossible']
  out[base]['controls']={'actual_raw_pairs_recovered':len(true),'relative_positive_not_excluded':True,'norm_positive_not_excluded':True}
 print(json.dumps({'reported_table':list(f.items()),'bases':out},ensure_ascii=False,indent=2))
if __name__=='__main__':main()

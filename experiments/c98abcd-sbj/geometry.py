"""C98-B2. Geometry of a published example only. All units are indices or half-pixels."""
from fractions import Fraction as F
import itertools, json, hashlib
from collections import Counter
assert __debug__
cases={"T":[[7,32,36,41,48,54,64],[8,118,153,204,275],[8,47,118,134,153,204,228,275]],"P":[[231,785,867,981,1176,1306,1534],[117,647,810,1054,1396],[117,305,647,720,810,1054,1176,1396]]}
def J(v):
 return json.dumps(v,sort_keys=True,separators=(',',':'))+'\n'
def sha(v):return hashlib.sha256(J(v).encode('ascii')).hexdigest()
def points(g,start):return tuple(itertools.accumulate(g,initial=start))
def loss(c,s,unit):
 # At each slope, place the intercept midway between the extreme offsets.
 # A minimum occurs where two residuals cross, or at slope zero.
 if unit:
  z=[x-y for x,y in zip(s,c,strict=True)]
  return F(max(z)-min(z),2)
 bn=s[-1]-s[0];bd=1
 for i in range(1,len(s)):
  for j in range(i):
   a=s[i]-s[j];d=c[i]-c[j];l=h=d*s[i]-a*c[i]
   for x,y in zip(s,c):
    u=d*x-a*y
    if u<l:l=u
    if u>h:h=u
    if (h-l)*bd>=bn*d:break
   if (h-l)*bd<bn*d:bn=h-l;bd=d
 return F(bn,2*bd)
def dual(c,s):
 # Feasibility for target range w: all intervals [(ds-w)/dc,(ds+w)/dc]
 # share one nonnegative slope. A lower endpoint may meet any upper.
 ps=[(s[j]-s[i],c[j]-c[i])for i,j in itertools.combinations(range(len(c)),2)]
 return max(F(dx*v-du*y,2*(v+y))for dx,y in ps for du,v in ps)
def remove(x,ids):return tuple(t for j,t in enumerate(x)if j not in ids)
def scores(c,s,unit):
 n=max(len(c),len(s));m=abs(len(c)-len(s));z={}
 for omit in itertools.combinations(range(n),m):
  v,w=(remove(c,omit),s)if len(c)>len(s)else(c,remove(s,omit))
  z[omit]=loss(v,w,unit)
 q=min(z.values())
 return [q,[k for k,b in z.items()if b==q]]
def frac(v):return [v.numerator,v.denominator]
def compare(d,unit):
 c,s5,s8=d; series=[]
 gaps=[y-x for x,y in zip(c,c[1:])]
 for g in itertools.permutations(gaps):
  x=points(g,c[0]);series.append([scores(x,s8,unit),scores(x,s5,unit)])
 orig=series[0];out=[]
 assert len(series)==720
 for i in range(2):
  ys=[z[i][0]for z in series];m=ys[0]
  row=[frac(m),orig[i][1]]
  for n in (720,120):
   row.append([sum(y<m for y in ys[:n]),sum(y==m for y in ys[:n])])
  out.append(row+[sha(list(map(frac,ys)))])
 out.append([sum(all(z[j][0]<=orig[j][0]for j in range(2))for z in series[:n])for n in(720,120)])
 return out
def toys():
 assert loss([0,1,4],[1,3,9],False)==0
 assert loss([0,1,4],[1,3,9],True)==2
 assert loss([0,1,2],[1,3,9],False)==1
 assert scores([2,3,4],[5,6,7,8],True)==[0,[(0,),(3,)]]
 assert scores([1,2,3],[4,5],False)==[0,[(0,),(1,),(2,)]]
 n=0
 for a,b in itertools.product(itertools.combinations(range(7),4),repeat=2):
  assert loss(a,b,False)==dual(a,b)
  n+=1
 return n
assert toys()==1225
def main():
 print(J({k:compare(cases[k[0]],k=='P1')for k in ['T','P','P1']}),end='')
if __name__=='__main__':main()

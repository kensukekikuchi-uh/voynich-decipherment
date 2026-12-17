"""C133-P. Conditional tropical sign geometry; no ephemeris, dates, downloads or source files."""
import itertools, math, json, hashlib, sys
from pathlib import Path
assert __debug__
R=math.pi/180
def sin(t):return math.sin(R*t)
def cos(t):return math.cos(R*t)
def arg(y,x):return math.atan2(y,x)/R
def lift(x,near):return near+(x-near+180)%360-180
def pos(l,e):return cos(l),sin(l)*cos(e),sin(l)*sin(e)
def t0(l,e,p,h):
 x,y,z=pos(l,e)
 a=lift(arg(y,x),l)
 return a-math.acos((sin(h)-sin(p)*z)/(cos(p)*math.hypot(x,y)))/R
def horizon(t,e,p):
 # Normal n of the instantaneous horizon is the zenith. Its dot product
 # with an ecliptic unit vector is A cos l + B sin l. Select the eastern root.
 A=cos(t)*cos(p)
 B=sin(t)*cos(p)*cos(e)+sin(p)*sin(e)
 l=arg(A,-B)
 x,y,z=pos(l,e)
 if -sin(t)*x+cos(t)*y<0:l+=180
 return lift(l,t+90)
def bracket(fun,value,a,b):
 assert fun(a)<=value and value<=fun(b)
 for _ in range(65):
  m=(a+b)/2
  if fun(m)<=value:a=m
  else:b=m
 return (a+b)*0.5
def angle(x):return round(x*1000000)
def test():
 total=0
 for p,e in itertools.product([0,21,44,-35],[0,12,24]):
  for l in range(0,361,3):
   t=t0(l,e,p,0)
   assert abs(l-horizon(t,e,p))<1e-10
   assert abs(t0(l,e,p,-5/6)-t)<3
   xx,yy,zz=pos(l+180,e);x,y,z=pos(l,e)
   assert max(abs(x+xx),abs(y+yy),abs(z+zz))<1e-12
   assert -sin(t)*x+cos(t)*y>0
   assert -sin(t)*xx+cos(t)*yy<0
   total+=1
 assert abs(t0(360,0,0,-5/6)-(270-5/6))<1e-11
 return total
def solve(p10,e10,hmin,tau,sign):
 e=e10/10;p=p10/10;h=-hmin/60
 lo,hi={270:(288,310),330:(330,375)}[sign]
 spin=(15*1.0027379)*tau/60
 def time(x):return t0(x,e,p,h)
 def inv(value):
  if value<=time(lo):return lo
  if value>=time(hi):return hi
  return bracket(time,value,lo,hi)
 L=inv(t0(sign,e,p,0))
 U=inv(t0(sign+30,e,p,0)+spin)
 assert U>L
 # Independent direct sign membership at both edges of a continuous time interval.
 # Check an offset grid and both sides of each interior threshold.
 anchors=[lo+(hi-lo)*(i+0.3)/500 for i in range(500)]
 for x in (L,U):
  anchors.extend(q for q in [x-1e-5,x+1e-5]if lo<q<hi)
 for x in anchors:
  y=time(x)
  east=horizon(y,e,p);before=horizon(y-spin,e,p)
  assert east>=before-1e-10
  assert (east>=sign and before<sign+30)==(L<=x<U)
  if not hmin:assert abs(x-east)<1e-10
 if not hmin and tau==0:assert abs(L-lo)<1e-9 and abs(U-sign-30)<1e-9
 return [p10,e10,hmin,tau,sign,angle(L),angle(U),angle(U-L),int(abs(L-lo)<1e-10 and abs(U-hi)<1e-10)]
def compute():
 return [solve(*v)for v in itertools.product((430,438,450),(230,235,240),(0,50),(0,60),(270,330))]
def encode(q):return (json.dumps(q,separators=(',',':'))+'\n').encode()

def main():
 assert test()==1452
 if sys.argv[1:]==['--toys']:
  print('1,452 geometric consistency checks passed.');return
 q=compute()
 assert len(q)==72 and len({tuple(row[:5])for row in q})==72
 assert all(r[8]==int(r[3]>0 and (r[2]==0 or r[4]==270))for r in q)
 assert hashlib.sha256(encode(q)).hexdigest()=='0134ad1720222cca45553c561324085ce5416eb141b18861fb87c96dc405be47'
 assert encode(q)==Path(__file__).with_name('angles.json').read_bytes()
 print('All 72 angular intervals matched.')
if __name__=='__main__':main()

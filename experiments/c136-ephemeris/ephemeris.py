"""Four dated estimates via VSOP87E. Reads user-provided local IMCCE data; never downloads."""
import hashlib,re,sys,json,math
from pathlib import Path
from functools import lru_cache
from datetime import date,timedelta
FILES={"VSOP87E.ear":[741342,"d0781ee55a8215787c5d3dfc020a4c9f2ca61c1dbd8f7d67d5a96e6f7b47b5cb",5574],"VSOP87E.mar":[1009869,"77977d409aa3a88c24321a47634dbd55a9afdc799a179977e7ab1919339da36e",7593],"VSOP87E.sun":[884716,"ef9fe6239d8c2c9b451dfd8dfa5fbaf1427003cf0d58e995a3c36c4e590cfbbc",6652],"vsop87.chk":[104341,"f8fa52449262be05a22a96840c1acbad0b35c8999e00b5c0477ba8a91a67a51a",2001]}
def ser(x):return (json.dumps(x,separators=(',',':'),sort_keys=True)+'\n').encode()
def digest(x):return hashlib.sha256(x).hexdigest()
def fp(x):return digest(ser(x))
def parse136(raw):
 for f,check in FILES.items():
  b=raw[f]
  assert [len(b),digest(b),len(b.decode('ascii').splitlines())]==check
 bodies={};bands={}
 for name,suffix,num in [('EARTH','ear',3),('MARS','mar',4),('SUN','sun',9)]:
  lines=raw['VSOP87E.'+suffix].decode('ascii').splitlines()
  cursor=0;units=[]
  for v in (1,2,3):
   axis=[]
   for p in range(6):
    parts=lines[cursor].split();cursor+=1
    assert parts[:8]==['VSOP87','VERSION','E5',name,'VARIABLE',str(v),'(XYZ)','*T**'+str(p)]
    n=int(parts[8])
    assert parts[9:]==['TERMS','BARYCENTRIC','DYNAMICAL','ECLIPTIC','AND','EQUINOX','J2000']
    group=[]
    for r in range(n):
     line=lines[cursor];cursor+=1
     assert line[1:5]==f'5{num}{v}{p}' and int(line[5:10])==r+1
     fields=re.findall(r'[+\-]?\d+\.\d+',line)
     assert len(fields)==5
     group.append(tuple(map(float,fields[-3:])))
    axis.append(group)
   units.append(axis)
  assert cursor==len(lines)
  bodies[name]=units
  bands[name]=[[len(g) for g in a]for a in units]
 @lru_cache(maxsize=512)
 def position(name,jd):
  t=(jd-2451545.0)/365250.0
  return tuple(math.fsum(t**p*math.fsum(a*math.cos(b+c*t)for a,b,c in g)for p,g in enumerate(axis))for axis in bodies[name])
 chk=raw['vsop87.chk'].decode('ascii').splitlines();deviations=[]
 for name in bodies:
  epochs=[]
  for idx,line in enumerate(chk):
   if not re.search(r'VSOP87E\s+'+name+r'\s+JD',line):continue
   jd=float(re.search(r'JD\s*([\d.]+)',line)[1])
   epochs.append(jd)
   V=chk[idx+1].split()
   assert V[::3]==['x','y','z'] and V[2::3]==['au','au','au']
   assert [x for x in chk[idx+2].split()[::3]]==["x'","y'","z'"]
   deviations.extend(abs(x-float(y))for x,y in zip(position(name,jd),V[1::3]))
  assert epochs==[2451545.-36525.*i for i in range(10)]
 assert len(deviations)==90 and max(deviations)<=1e-8
 return position,[fp(bands),len(deviations),math.ceil(1e12*max(deviations))]

def julian(d):
 y,m,day=d.year,d.month,d.day
 a=(14-m)//12; y=y+4800-a; m=m+12*a-3
 return day+(153*m+2)//5+365*y+y//4-32083-0.5
def deltat(d):
 u=(d.year+(d.month-.5)/12-1000)/100
 return 1574.2-556.01*u+71.23472*u**2+0.319781*u**3-0.8503463*u**4-0.005050998*u**5+0.0083572073*u**6
def diff(x,y):return tuple(u-v for u,v in zip(x,y))
def wrap(l,r):return abs((math.degrees(l-r)+180)%360-180)
def calc(position,d):
 t=julian(d)+deltat(d)/86400
 tau=499.004783836/86400
 earth=position('EARTH',t)
 v=diff(position('EARTH',t+.01),position('EARTH',t-.01))
 geometric=[];apparent=[]
 for obj in ('MARS','SUN'):
  z=diff(position(obj,t),earth)
  geometric.append(math.atan2(z[1],z[0]))
  for i in range(3):
   z=diff(position(obj,t-math.hypot(*z)*tau),earth)
  D=math.hypot(*z)
  x,y,_=tuple(a/D+b*tau/.02 for a,b in zip(z,v))
  apparent.append(math.atan2(y,x))
 return wrap(*geometric),wrap(*apparent)
def toys():
 assert julian(date(2000,1,1))==2451557.5 and julian(date(1582,10,4))==2299159.5
 assert julian(date(1400,3,1))-julian(date(1400,2,28))==2
 # The four particular windows span no Julian-only leap day.
 for a in range(-720,721,3):
  assert math.isclose(wrap(math.radians(a),0),min(a%360,-a%360),abs_tol=1e-11)
 for a in (0,60,90,120,180,210,300,359):
  def mock(name,jd):
   if name=='EARTH':return (0.,0.,0.)
   q=0. if name=='SUN' else math.radians(a)
   return (math.cos(q),math.sin(q),1.)
  assert max(abs(ang-min(a,360-a))for ang in calc(mock,date(1450,1,1)))<1e-10
 return [481,8]
def study136(pos):
 a=date(1390,4,15)
 windows=[(a-timedelta(238),a,date(1390,3,21),60,239),
          (date(1390,7,20),date(1391,3,18),date(1390,9,11),120,242),
          (date(1410,3,3),date(1410,4,15),date(1410,4,11),90,44),
          (date(1435,1,3),date(1435,9,25),date(1435,6,15),120,266)]
 out=[]; targets=(60,90,120,180)
 for left,right,which,target,n in windows:
  assert left<=which<=right and julian(right)-julian(left)+1==(right-left).days+1==n
  best=[];counts=[0]*4
  for j in range(n):
   d=left+timedelta(j);g,a=calc(pos,d)
   if which==d:G,A=abs(g-target),abs(a-target)
   ds=[abs(a-k)for k in targets]
   best.append(min(ds))
   if min(ds)<=.5:counts[ds.index(min(ds))]+=1
  out.append([round(G*1e6),round(A*1e6),int(G<=.5),int(A<=.5),n,sum(counts),counts,round(min(best)*1e6),sum(x<A for x in best)])
 return out
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Do not disable assertions')
 assert toys()==[481,8]
 root=Path(sys.argv[1])
 pos,pr=parse136({k:(root/k).read_bytes()for k in FILES})
 assert pr[1]==90
 out=ser(study136(pos))
 assert out==Path(__file__).with_name('expected.jsonl').read_bytes()
 print('C136-E2 OK',digest(out))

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

class JulianDate:
 def __init__(self,y,m,d):
  self.year=y;self.month=m;self.day=d
def days155():
 a=date(1390,4,15)-timedelta(days=238)
 b=(date(1400,3,1)-a).days
 ds=[a+timedelta(days=s) if s<b else JulianDate(1400,2,29)if s==b else a+timedelta(days=s-1)
     for s in range(-3520,4096)]
 assert len(ds)==7616 and 0<b<4096
 assert all(julian(d)==julian(a)+i-3520 for i,d in enumerate(ds))
 assert [ds[3520+j] for j in (213,310,334,387,575)]==[date(1390,3,21),date(1390,6,26),date(1390,7,20),date(1390,9,11),date(1391,3,18)]
 return ds
def angles155(pos,reverse=False):
 ds=days155()
 target=(60,90,120,180)
 r=[[0]*len(ds)for _ in range(2)]
 for j in range(len(ds)):
  i=len(ds)-1-j if reverse else j
  g,a=calc(pos,ds[i])
  for k,v in enumerate([a,g]):
   r[k][i]=round(1e9*min(abs(v-t) for t in target))
 return list(map(tuple,r))

def cells155(n,T,R,V,shape):
 # Every event offset i contributes constant phase masks throughout its interval of inclusion.
 a,b,h=shape;E=h+b
 F=(1<<n)-1
 def mask(i,k):
  p=((1<<k)-1)<<((i-k+1)%n)
  return (p&F)|(p>>n)
 def add(s,x):
  A,J,B,L,H=s
  p,q=mask(x,a),mask(x-h,b)
  return (A|p if x in R else A,J|p if x in T else J,B|q if x in T else B,L|p,H|q)
 left=(0,)*5;starts={0,n-E+1};neg={};pos=[(0,)*5];k=0
 for x in V:
  if x<E-n or x>=n:continue
  if x<0:
   starts.add(-x);neg[-x]=x
  elif x>=E:
   starts.add(n-x);pos.append(add(pos[-1],x));k+=1
  else:left=add(left,x)
 pp=set(n-x for x in V if E<=x<n)
 cuts=sorted(starts)
 for u,w in zip(cuts,cuts[1:]):
  if u in neg:left=add(left,neg[u])
  if u in pp:k-=1
  A,J,B,L,H=(x|y for x,y in zip(left,pos[k]))
  yield u,w,(B.bit_count(),(B|J).bit_count(),A.bit_count(),L.bit_count(),H.bit_count(),(L|H).bit_count())

def gate155(n,z,o):
 b,j,a,l,h,u=[abs(2000*(x-o)-2*t*(n-o))<=n-o for x,t in zip(z,[291,580,403,856,862,985])]
 return (b,b and j,b and j and a,l and h,l and h and u,b and j and a and l and h and u)

def analyze155(errors):
 assert len(errors)==7616
 left=3520
 w1=errors[left:left+239];w2=errors[left+334:left+576];bridge=errors[left+239:left+334]
 r,t=w1[213],w2[53]
 local=[r,t,min(w1),min(w2),w1.count(min(w1)),w2.count(min(w2)),min(bridge),sum(x<=t for x in bridge),
        errors[left+310],int(errors[left+310]<=t)]
 for o in (0,1):
  local.append([i for i in range(242,1096)if gate155(1095,[i]*6,o)[0]])
 if not 0<t<r<=500000000 or min(w1)!=r or min(w2)!=t:return [local,[]]
 T={i-left for i,x in enumerate(errors) if x<=t};R={i-left for i,x in enumerate(errors) if x<=r}
 V=[i-left for i,x in enumerate(errors) if x<=500000000]
 assert T<=R<=set(V) and 387 in T and 213 in R
 rr=[[[]for _ in range(6)]for __ in range(2)]
 for n in range(576,4097):
  a=[[0]*6 for o in range(2)];count=0
  for start,stop,z in cells155(n,T,R,V,(239,242,334)):
   assert start==count<stop
   for o in (0,1):
    for i,f in enumerate(gate155(n,z,o)):
     if f:a[o][i]+=stop-start
   count=stop
  assert count==n-575
  for o in (0,1):
   for k,x in enumerate(a[o]):rr[o][k].append(x)
 def entry(v):
  return [sum(x>0 for x in v),sum(v),next((i+576 for i,x in enumerate(v)if x),-1),fp(v),v[1095-576]]
 return [local,[[entry(v)for v in r]for r in rr]]

def toy155():
 import random
 rnd=random.Random(578105)
 rows=per=0
 for a,b,h in ((2,3,3),(4,3,5),(3,4,3)):
  for n in range(b+h,38):
   for turn in range(6):
    d={i:rnd.randrange(1+turn) for i in range(b+h-n,n)}
    T={i for i,x in d.items()if x<1}
    R={i for i,x in d.items()if x<2}
    V=sorted(i for i,x in d.items()if x<3)
    allcells=[]
    for y,z,v in cells155(n,T,R,V,(a,b,h)):
     allcells+=[v]*(z-y)
    assert len(allcells)==n-h-b+1
    for i,expect in enumerate(allcells):
     def loc(w,container):
      return (w+i)%n-i in container
     W=range(n)
     p={s for s in W if any(loc(j+s,T) for j in range(a))}
     q={s for s in W if any(loc(h+j+s,T) for j in range(b))}
     r={s for s in W if any(loc(j+s,R) for j in range(a))}
     x={s for s in W if any(loc(j+s,V) for j in range(a))}
     z={s for s in W if any(loc(h+j+s,V) for j in range(b))}
     assert expect==tuple(map(len,[q,p|q,r,x,z,x|z]))
     rows+=1;per+=n
 for o in (0,1):
  for i in range(580,584):
   assert gate155(2000+o,[i+o]*6,o)[0]==(i in (581,582,583))
 synthetic=[1000000000]*7616
 assert not analyze155(synthetic)[1]
 synthetic[3520+213]=2;synthetic[3520+387]=1
 assert analyze155(synthetic)[0]==[2,1,2,1,1,1,1000000000,0,1000000000,0,[319],[319]]
 return rows,per

def summary155(prev,h,r):
 assert prev==[['b34e66045b1964d3a2f74255774389224c6bc31cb1e6e96499b389803a577526',90,50],'b107cc4e83553a8e5c6407a09d2f9928e8435b190e707a24a95eed2ecd4996fe']
 assert len(r)==len(h)==2 and all(len(q)==64 for q in h)
 for local,D in r:
  a,b,m,u,s,t,g,z,k,w,ii,oo=local
  assert (a,b)==(m,u) and s==t==z==1 and 0<g<b<a<=500000000 and k>b and not w
  for o,vs in enumerate(D):
   assert (ii,oo)[o]==[v for v in range(1096) if gate155(1095,[v]*6,o)[0]]==[319]
   assert len(vs)==6 and all(x[4]==0 for x in vs)
   for i,(n,q,p,d,f) in enumerate(vs):
    assert 0<=n<=3521 and n<=q<=6200481 and 0<=f<=520 and len(d)==64
    if n==0:assert p==-1 and q==0 and d==fp([0]*3521)
    else:assert 576<=p<=4096
    if n==1:
     assert q<=p-575 and d==fp([q if j==p else 0 for j in range(576,4097)])
   for i,j in [(0,1),(1,2),(3,4),(2,5),(4,5)]:
    assert vs[i][0]>=vs[j][0] and vs[i][1]>=vs[j][1]
    assert vs[j][2]==-1 or vs[i][2]<=vs[j][2]
   assert vs[-1][:3]==([1,73,1026] if o==0 else [0,0,-1])
 for t,k in zip([291,580,403,856,862,985],[299,595,413,878,884,1011]):
  assert [j for j in range(1027) if abs(2000*j-2*t*1026)<=1026]==[k]

def main155():
 if not __debug__:raise RuntimeError('Keep assertions enabled')
 assert toys()==[481,8] and toy155()==(8934,241092) and len(days155())==7616
 if sys.argv[1:]==['--toys']:
  print('Calendar, geometry and 8,934 cut comparisons passed.');return
 raw=Path(__file__).with_name('expected.jsonl').read_bytes()
 assert digest(raw)=='ec7d3359fa5fbf3a20e8242128754be128bfc082c0322fca5f1c75632dccdfaf'
 prev,h,r=map(json.loads,raw.splitlines())
 summary155(prev,h,r)
 if sys.argv[1:]!=['--aggregates']:
  assert len(sys.argv)==2,'supply a directory with four local IMCCE files'
  root=Path(sys.argv[1])
  src={f:(root/f).read_bytes() for f in FILES}
  pos,pr=parse136(src)
  del src
  assert [pr,fp(study136(pos))]==prev
  angles=angles155(pos);assert list(map(fp,angles))==h
  assert angles155(pos,True)==angles
  assert list(map(analyze155,angles))==r
 print('Full-six results [length count, placements, least length or -1], I then O, apparent then geometric:')
 print([[z[-1][:3]for z in groups]for _,groups in r])

if __name__=='__main__':main155()

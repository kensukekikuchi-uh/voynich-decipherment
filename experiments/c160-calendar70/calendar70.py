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


# Whole source-year interval, keeping only starts where h consecutive days fit.
rates160=[(856,403),(862,291),(985,580),(449,149),(1000,899)]
def masks160():
 def idx(y,x):return (x-date(y,1,1)).days
 def mask(y,d,m,k):
  s=idx(y,d)
  return (list(range(s,s+k)),idx(y,m))
 A=mask(1389,date(1390,4,15)-timedelta(238),date(1390,3,21),239)
 B=mask(1389,date(1390,7,20),date(1390,9,11),242)
 C=mask(1410,date(1410,3,3),date(1410,4,11),44)
 D=mask(1435,date(1435,1,3),date(1435,6,15),266)
 assert all(julian(date(y+1,1,1))-julian(date(y,1,1))==365 for y in [1389,1390,1391,1410,1435])
 assert B[0][0]-A[0][0]==334 and A[1]-A[0][0]==213 and B[1]-A[0][0]==387
 assert idx(1389,date(1391,3,18))==B[0][-1] and idx(1410,date(1410,4,15))==C[0][-1] and idx(1435,date(1435,9,25))==D[0][-1]
 return [(0,A[0],[A[1]]),(0,B[0],[B[1]]),(0,A[0]+B[0],[A[1],B[1]]),(1,C[0],[C[1]]),(2,D[0],[D[1]])]
def series160(pos,rev=False):
 ds=[(1389,1095),(1410,365),(1435,365)]
 out=[[[],[],[]],[[],[],[]]]
 for i,(y,n) in enumerate(ds):
  start=date(y,1,1)
  for j in (reversed(range(n)) if rev else range(n)):
   d=start+timedelta(j)
   assert julian(d)==julian(start)+j
   g,a=calc(pos,d)
   for k,x in enumerate((a,g)):
    err=round(min(abs(x-r) for r in (60,90,120,180))*1e9)
    out[k][i].append(err)
  if rev:
   for row in out:row[i].reverse()
 return out

def overlap160(xs,inds,c):
 n=len(xs)
 m=sum(1<<j for j,x in enumerate(xs) if x<=c)
 b=m|(m<<n)
 k=0
 for d in inds:k|=b>>d
 return m.bit_count(), k&((1<<n)-1)
def rounded160(n,m,t,o):
 x=m.bit_count()-o*(m&1)
 return int(abs(2000*x-2*t*(n-o))<=n-o)
def cell160(xs,inds,marks,tar):
 n=len(xs)
 assert inds==sorted(set(inds)) and 0<=inds[0]<=inds[-1]<n and set(marks)<=set(inds)
 best=min(xs[d] for d in marks)
 least=min(xs[d] for d in inds)
 ties=sum(xs[d]==least for d in inds)
 w=sum(xs[d]<=500000000 for d in inds)
 counts,masks=zip(*(overlap160(xs,inds,c) for c in (500000000,best)))
 c=[m.bit_count()for m in masks]
 col=[((masks[0]>>s)&1)+2*((masks[1]>>s)&1) for s in range(n)]
 gate=[sum(rounded160(n,m,t,o)<<i for i,(t,m)in enumerate(zip(tar,masks)))for o in range(2)]
 return [n,inds[0],len(inds),best,least,ties,w,*counts,*c,fp(col),*gate]
def score160(years):
 assert [len(x)for x in years]==[1095,365,365]
 return [[cell160(years[i][:len(years[i])-h+1],ids,marks,ts)for (i,ids,marks),ts in zip(masks160(),rates160)]for h in (69,70,71,1)]
def toy160():
 masks160()
 forms=phases=0
 import random
 rnd=random.Random(1970160)
 for n in range(2,29):
  for _ in range(35):
   xs=[rnd.choice([0,1,499999999,500000000,500000001,550000000])for i in range(n)]
   ids=sorted(rnd.sample(range(n),rnd.randrange(1,n+1)))
   marks=ids[::2];w=[xs[d]for d in ids];r=min(xs[d]for d in marks)
   v=[min(xs[(s+i)%n]for i in ids)for s in range(n)]
   code=[(t<=500000000)+2*(t<=r)for t in v]
   total=[[sum(bool(x&k)for x in code[o:])for k in (1,2)]for o in (0,1)]
   targets=[round(a*1000/n)for a in total[0]]
   flags=[]
   for o in (0,1):
    flags.append(sum(1<<j for j,(x,t)in enumerate(zip(total[o],targets)) if (2*t-1)*(n-o)<=2000*x<=(2*t+1)*(n-o)))
   assert cell160(xs,ids,marks,targets)==[n,ids[0],len(ids),r,min(w),w.count(min(w)),sum(q<=500000000 for q in w),
    sum(x<=500000000 for x in xs),sum(x<=r for x in xs),*total[0],fp(code),*flags]
   forms+=1;phases+=n
 for o in (0,1):
  for t in range(500,505):
   assert all(rounded160(2000+o,((1<<j)-1)<<o,t,o)==(abs(2*t-j)<=1) for j in range(2*t-2,2*t+3))
 mock=[[500000000]*n for n in [1095,365,365]]
 s=score160(mock)
 assert all(a[0]==a[7]==a[8]==a[9]==a[10] for r in s for a in r)
 return [forms,phases]

def audit160(prev,daily,z):
 assert prev==[['b34e66045b1964d3a2f74255774389224c6bc31cb1e6e96499b389803a577526',90,50],'b107cc4e83553a8e5c6407a09d2f9928e8435b190e707a24a95eed2ecd4996fe']
 assert len(daily)==len(z)==2 and all(len(row)==3 and all(len(h)==64 for h in row) for row in daily)
 for i,sol in enumerate(z):
  assert len(sol)==4
  for u,(h,g) in enumerate(zip([69,70,71,1],sol)):
   assert len(g)==5
   for j,(r,(year,inds,marks),(t,w)) in enumerate(zip(g,masks160(),rates160)):
    n,b,k,chosen,least,ties,local,nlo,nhi,x,y,d,I,O=r
    assert n==[1095,365,365][year]-h+1 and b==inds[0] and k==len(inds)
    assert 0<=chosen==least<=500000000 and ties==1 and 1<=local<=min(k,nlo)
    assert 1<=nhi<=nlo<=n and k<=y<=x<=n and len(d)==64
    assert r[:3]+r[5:]==z[0][u][j][:3]+z[0][u][j][5:]
    for o,v in enumerate((I,O)):
     p,q=[int(abs(2000*(m-o)-2*f*(n-o))<=n-o)for f,m in ((t,x),(w,y))]
     assert v==p+2*q
   a,b,c,_,_=g
   assert c[6]==a[6]+b[6] and b[3]==c[3]<a[3] and b[7:9]==c[7:9]
   assert a[7]==c[7] and c[8]<=a[8]
   assert max(a[9],b[9])<=c[9]<=min(a[0],a[9]+b[9])
   assert b[10]<=c[10]<=min(a[0],a[10]+b[10])
   assert [sum(x[j].bit_count()for x in g)for j in (12,13)]==[[2,1],[10,5],[5,6],[1,1]][u]
  for row,pair in zip(sol[1],[[878,413],[884,299],[1011,595],[133,44],[296,266]]):
   assert row[9:11]==pair

def main160():
 if not __debug__:raise RuntimeError('Keep assertions enabled')
 assert toys()==[481,8] and toy160()==[945,14175]
 if sys.argv[1:]==['--toys']:
  print('Calendar and geometry checks, 945 toy layouts and 14,175 phases passed.');return
 buf=Path(__file__).with_name('expected.jsonl').read_bytes()
 assert digest(buf)=='86916446950a23dd38074b141b565b2e84cfdba441fbb3b4402c02d704ea841b'
 p,h,r=map(json.loads,buf.splitlines())
 audit160(p,h,r)
 if sys.argv[1:]!=['--aggregates']:
  assert len(sys.argv)==2,'supply a directory with four matching local IMCCE files'
  raw={k:(Path(sys.argv[1])/k).read_bytes()for k in FILES}
  pos,pr=parse136(raw);del raw
  assert [pr,fp(study136(pos))]==p
  data=series160(pos)
  assert [list(map(fp,q))for q in data]==h and data==series160(pos,True)
  assert list(map(score160,data))==r
 print('70 days, hit shifts [any, at least as good as named result], denominators 1026/1026/1026/296/296:')
 print([row[9:11]for row in r[0][1]])
if __name__=='__main__':main160()

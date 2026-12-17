"""Can a line-dependent spelling bit survive endpoint-preserving shuffling? Synthetic inputs only."""
import sys,hashlib,json,math,bisect
from pathlib import Path
from itertools import combinations
import numpy as np

def ser(x):return (json.dumps(x,separators=(',',':'))+'\n').encode('ascii')
def digest(b):return hashlib.sha256(b).hexdigest()
def fp(x):return digest(ser(x))
def binsha(a):return digest(np.asarray(a,dtype='<u2').tobytes())
def randomdraw(tag):
 h=hashlib.shake_256(tag.encode('ascii')).digest(180000)
 i=0
 def draw(n):
  nonlocal i
  while True:
   v=h[i]+256*h[i+1]
   i+=2
   if v<65536-65536%n:return v%n
 return draw

def streams(r):
 f=randomdraw('C168:L:%d:W'%r)
 x=np.array([(f(150),f(8))for _ in range(37554)],dtype=np.int32)
 b,u=x.T
 parity=np.arange(len(b),dtype=np.int32)//11%2
 return [b]+[b+150*(parity^(u>=p))for p in range(4,8)]

def shuffle(draw,split,lines=(18,)*189+(12,),width=11):
 # Within each page, shuffle one list of interior absolute indices, or two lists by parity.
 ptr=0
 dest=list(range(sum(lines)*width))
 for n in lines:
  for k in range(split+1):
   loc=[ptr+i*width+j for i in range(k,n,split+1)for j in range(1,width-1)]
   src=loc[:]
   for i in reversed(range(1,len(loc))):
    j=draw(i+1)
    src[i],src[j]=src[j],src[i]
   for p,q in zip(loc,src):dest[p]=q
  ptr+=n*width
 return dest
def panels(r):
 x=streams(r)
 perms=[np.array([shuffle(randomdraw('C168:L:%d:%s:%d'%(r,v,s)),t)
                    for s in range(20)],dtype=np.int32)for t,v in enumerate('OP')]
 assert all(len(np.unique(a))==([150]+[300]*4)[k]for k,a in enumerate(x))
 return x,perms
def signs(data):
 x,y=data
 return list(map(binsha,x+y))
def preflight():return [signs(panels(i))for i in range(3)]

def counts(seq,n,split,width=11):
 # Sort each row, disallow equal copies, collapse within-line repeated pairs by unique row+edge keys.
 z=np.sort(seq.reshape(-1,width).astype(np.int32),axis=1)
 a,b=np.triu_indices(width,1)
 h=np.arange(len(z),dtype=np.int32)
 coded=z[:,a]*n+z[:,b]+h[:,None]*(n*n)
 keys=np.unique(coded)
 row,p=np.divmod(keys,n*n)
 return np.bincount(split[row]*(n*n)+p,minlength=2*n*n).reshape(2,n,n)

def bound(z,s,scale):
 # z is the integer numerator; denominator is sqrt(20*(s+10)).
 a=math.isqrt((int(z)*scale)**2//(20*(int(s)+10)))
 return a if z>=0 else -a

def pairrank(O,S,idx,Q,lam):
 scale=10**13
 I,J=idx
 a=20*O-S
 w=a/np.sqrt(20.0*(S+10))
 rhs=np.bincount(I,weights=w,minlength=len(Q))+np.bincount(J,weights=w,minlength=len(Q))
 beta=np.linalg.solve(Q,rhs)
 coeff=[round(float(b)*scale)for b in beta]
 z=[bound(x,y,scale)for x,y in zip(a.tolist(),S.tolist())]
 i=I.tolist();j=J.tolist()
 # Residual of the normal equations in scaled integer units. Integer division costs <1 per incident edge.
 for attempt in range(2):
  center=[p-coeff[g]-coeff[h]for p,g,h in zip(z,i,j)]
  err=[0]*len(Q)
  for p,g,h in zip(center,i,j):err[g]+=p;err[h]+=p
  if attempt==0:
   offset=np.linalg.solve(Q,np.array(err,dtype=np.float64))
   coeff=[x+round(float(d))for x,d in zip(coeff,offset)]
  else:
   R=max(abs(x)+int(Q[t,t])for t,x in enumerate(err))
   break
 ceilroot=math.isqrt(len(Q)-1)+1
 delta=1+2*((ceilroot*R+lam-1)//lam)
 return intervals(center,delta)

def intervals(center,delta):
 order=sorted(center);m=len(center);w=2*delta
 return [(2*bisect.bisect_left(order,x-w)+1-m,2*bisect.bisect_right(order,x+w)-1-m)for x in center]

def nearest(z,d):
 x=abs(z)*1000000
 n=math.isqrt(x*x//d)
 gap=4*x*x-(2*n+1)**2*d
 if not gap:return None
 return (n+int(gap>0))*(-1 if z<0 else 1)

def spearman(A,B):
 lo=hi=p=q=u=v=0
 for (a,b),(c,d)in zip(A,B):
  t=(a*c,a*d,b*c,b*d)
  lo+=min(t);hi+=max(t)
  p+=0 if a<=0<=b else min(a*a,b*b)
  q+=max(a*a,b*b)
  u+=0 if c<=0<=d else min(c*c,d*d)
  v+=max(c*c,d*d)
 if not p*u:return None
 values={nearest(z,s)for z in (lo,hi)for s in (p*u,q*v)}
 return values.pop()if len(values)==1 else None

def estimate(raw,sums):
 n=len(raw[0])
 I,J=np.triu_indices(n,1)
 full=np.column_stack((raw[0,I,J],sums[0,I,J],raw[1,I,J],sums[1,I,J]))
 signature=fp(full.tolist())
 keep=(full[:,[1,3]]>=20).all(axis=1)
 I=I[keep];J=J[keep]
 same=(I//150==J//150)
 d=int(np.bincount(np.r_[I[same],J[same]],minlength=n).min())
 lam=2*d-150
 if lam<=0:return [signature,len(I),d,None]
 Q=np.zeros((n,n),dtype=float)
 Q[I,J]=Q[J,I]=1
 np.fill_diagonal(Q,Q.sum(1))
 rank=[pairrank(raw[k,I,J],sums[k,I,J],(I,J),Q,lam)for k in (0,1)]
 return [signature,len(I),d,spearman(*rank)]

def solve(pre):
 # 180 lines per ten-page block, all pages full except the very last.
 split=np.arange(3414,dtype=np.int32)//180%2
 rows=[]
 for r in range(3):
  data=panels(r)
  assert signs(data)==pre[r]
  X,Y=data
  for p,x in zip([0,4,5,6,7],X):
   n=300 if p else 150
   O=counts(x,n,split)
   for t,perms in enumerate(Y):
    S=sum(counts(x[a],n,split)for a in perms)
    rows.append([r,p,t]+estimate(O,S))
 by={(r,p,t):v for r,p,t,sha,m,d,v in rows}
 used=[(r,p,t)for r in range(3)for p,t in [(7,0),(7,1),(4,0),(0,0)]]
 ok=None if any(by[k]is None for k in used) else int(all((by[k]>=139000 if k[1:]==(7,0) else abs(by[k])<53000)for k in used))
 return [rows,ok]

def toys():
 for p in (False,True):
  seen=set()
  for i in range(300 if p else 150):
   text='%03d'%(i%150)+(str(i//150)if p else '')
   code=''.join(c*3 for c in text)
   out={code[:j]+code[j+1:]for j in range(len(code))}
   assert not (out&seen)
   seen|=out
 for t in range(2):
  sizes=[4,2];width=6
  perm=shuffle(randomdraw('C168:toy'),t,sizes,width)
  assert sorted(perm)==list(range(36))
  assert any(p!=q for p,q in enumerate(perm))
  for p,q in enumerate(perm):
   assert (p<24)==(q<24)
   if p%6 in (0,5):assert p==q
   if t:assert p//6%2==q//6%2
 n=8
 X=np.array([[0,0,1,1,2],[2,2,3,4,1],[0,1,1,1,2],[7,7,7,7,7]])
 got=counts(X,n,np.array([0,1,0,1]),5)
 check=np.zeros_like(got)
 for h,v in zip([0,1,0,1],X.tolist()):
  for i,j in combinations(sorted(set(v)),2):check[h,i,j]+=1
 a,b=np.triu_indices(n,1)
 assert np.array_equal(got[:,a,b],check[:,a,b])
 assert got[0,0,1]==2 and got[1,1,2]==1
 for o in range(-23,24):
  for s in [0,2,7,20,45,300]:
   x=bound(o,s,10**13)
   assert x*o>=0 and x*x*20*(s+10)<=(o*10**13)**2<(abs(x)+1)**2*20*(s+10)
 assert intervals([1,10,-1,8],1)==[(-3,-1),(1,3),(-3,-1),(1,3)]
 y=intervals([1,2,4,5],0)
 assert spearman(y,y)==1000000 and spearman(y,y[::-1])==-1000000
 assert spearman(intervals([2,2,2,2],0),y)is None
 # Exactly tied estimates have a rank enclosure, not a claimed resolution.
 assert intervals([0,0,2],0)==[(-2,0),(-2,0),(2,2)]
 a,b=np.triu_indices(6,1)
 Q=np.ones((6,6))+4*np.eye(6)
 scales=np.array([0,3,0,2,1,0])
 O=1+scales[a]+scales[b]
 R=pairrank(O,np.full_like(O,20),(a,b),Q,4)
 assert all(x<=0<=z for x,z in R)
 # A small graph with residuals known exactly up to one common positive factor.
 O=np.array([1,4,7,1,5,6,1,4,0,4,1,5,7,2,1])
 rhs=np.zeros(6,dtype=int)
 for g,h,x in zip(a,b,O):
  rhs[g]+=int(x)-1;rhs[h]+=int(x)-1
 # (4 I + J) inverse = I / 4 - J / 40.
 exact=40*(O-1)-10*(rhs[a]+rhs[b])+2*sum(rhs)
 approximate=pairrank(O,np.full_like(O,20),(a,b),Q,4)
 assert approximate==intervals(exact.tolist(),0)
 assert nearest(-3,36)==-500000 and nearest(0,1)==0
 return [450,282,36,30]


def check(raw):
 assert digest(raw)=='5c1497f161f45cfee53e853c0705d658343a3efbac47b57cf83cfa57d454049c'
 pre,sc=[json.loads(line)for line in raw.splitlines()]
 assert raw==ser(pre)+ser(sc)
 rows,flag=sc
 assert len(pre)==3 and all(len(r)==7 for r in pre)
 assert [r[:3] for r in rows]==[[r,p,t]for r in range(3)for p in [0,4,5,6,7]for t in range(2)]
 B={}
 for r,p,t,hs,m,d,u in rows:
  n=300 if p else 150
  assert len(bytes.fromhex(hs))==32 and 0<=d<=149 and n*d<=2*m<=n*(n-1)
  assert u is None or (2*d>150 and type(u)is int and abs(u)<=1000000)
  B[r,p,t]=u
 gate=[]
 for r in range(3):
  v,a,b,c=(B[r,p,t]for p,t in [(7,0),(7,1),(4,0),(0,0)])
  gate.append(None if None in (v,a,b,c)else (v>=139000 and max(abs(a),abs(b),abs(c))<53000))
 assert flag==(None if None in gate else int(all(gate)))
 return pre,sc

def main():
 if not __debug__:raise SystemExit('Assertions required')
 if sys.argv[1:]==['--toys']:
  assert toys()==[450,282,36,30]
  print('PASS: spellings, shuffles, line counts, integer and rank enclosures')
  return
 if sys.argv[1:]not in (['--aggregates'],['--exact']):raise SystemExit('--toys | --aggregates | --exact')
 raw=Path(__file__).with_name('expected.jsonl').read_bytes()
 pre,sc=check(raw)
 if sys.argv[1:]==['--exact']:
  assert preflight()==pre
  assert ser(solve(pre))==ser(sc)
 print('PASS: three panels and 30 group comparisons')
if __name__=='__main__':main()

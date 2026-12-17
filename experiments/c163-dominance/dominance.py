"""Interval proof for the two printed gap rows in the millet example."""
import hashlib, itertools, json, sys
from fractions import Fraction as F
from pathlib import Path
def ser(x):return (json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode('ascii')
def fp(x):return hashlib.sha256(ser(x)).hexdigest()
H=(4,2,6,2,7)
DATA=(
 ((18,12,34,10,41),5400,(-3,1,1,0,3),(52,34,12,0,46),143,300,443),
 ((17,12,34,14,53),5449,(-4,1,1,3,14),(97,34,12,258,761),1162,350,1512)
)
def interval(e,h,p):
 bottom=[];top=[]
 for a,b,c in zip(e,h,p):
  if c>0: l,m,u,v=c,1,c+1,0
  elif c<0:l,m,u,v=c-1,0,c,1
  else:l,m,u,v=-1,0,1,0
  bottom.append((F(a-u,b),v));top.append((F(a-l,b),m))
 bottom.append((F(0),0))
 lo=max(x for x,_ in bottom);hi=min(x for x,_ in top)
 a=min(v for x,v in bottom if x==lo);b=min(v for x,v in top if x==hi)
 assert lo<hi or(lo==hi and a and b)
 return lo,a,hi,b
def flat(Q):
 l,a,h,b=Q
 return [l.numerator,l.denominator,a,h.numerator,h.denominator,b]
def samples(e,m,Q,D):
 l,lc,r,rc=Q
 marks={l,r}
 if D:
  for y in range(1,m+1):
   for k in range(int(l*y),int(r*y)+1):
    x=F(k,y)
    if l<x<r:marks.add(x)
 else:
  for a in e:
   for k in range(2,2*m+1):
    x=F(2*a,k)
    if l<x<r:marks.add(x)
 v=sorted(marks)
 return sorted([x for x in v if (x!=l or lc)and(x!=r or rc)]+[(x+y)/2 for x,y in zip(v,v[1:])])
def costs(d,p,total,ends):
 K=[F(y*y,2 if ends and i in(0,len(d)-1)else 1)for i,y in enumerate(d)]
 A,B=F(0),None
 for a,b in zip(K+[sum(K)],list(p)+[total]):
  if not a:
   if b:return 0
   continue
  A=max(A,F(2*b-1,2)/a)
  z=F(2*b+1,2)/a
  B=min(B,z)if B is not None else z
 return int(B is None or (B>0 and A<=B))
def compositions(n,k):
 for v in itertools.combinations(range(1,n),k-1):
  yield tuple(y-x for x,y in zip((0,)+v,v+(n,)))
def classify(h,e,Q,D,vec):
 m=sum(h)-len(h)+1
 vals=samples(e,m,Q,D)
 assert vals
 # At each gap, store the comparison to every positive size as masks of sample intervals.
 table=[]
 for a,b in zip(e,h):
  r=[[0,0,0]for _ in range(m+1)]
  for k,t in enumerate(vals):
   ds=[abs(a*t.denominator-y*t.numerator)for y in range(m+1)]
   if D:ds=[d//t.denominator for d in ds]
   best=min(ds[1:])
   for y in range(1,m+1):
    for z,ok in enumerate([ds[y]>ds[b],ds[y]<ds[b],ds[y]!=best]):
     if ok:r[y][z]|=1<<k
  table.append(r)
 allmask=(1<<len(vals))-1
 out=[]
 for v in vec:
  bad=good=easy=miss=0
  for x,y in zip(v,table):
   a,b,c=y[x];bad|=a;good|=b;easy|=b==allmask;miss|=c
  out.append((not bad and good==allmask,not bad and bool(easy),not miss))
 return out
def solve():
 R=[];audit=[];Q=[]
 for e,k,d,s,total,extra,full in DATA:
  assert tuple(int(a-b*F(k,1000))for a,b in zip(e,H))==d
  v=interval(e,H,d)
  R.append(flat(v))
  Q.append(((F(k,1000),1,F(k,1000),1),(F(2*k-1,2000),1,F(2*k+1,2000),1),v))
  assert total+extra==full
  audit.append([sum(s),total,full,costs(d,s,total,False),costs(d,s,total,True)])
 vec=list(compositions(sum(H),len(H)))
 rows=[]
 for D in (True,False):
  for j in range(3):
   states=[classify(H,e,q[j],D,vec)for (e,*_),q in zip(DATA,Q)]
   for use in [[0],[1],[0,1]]:
    x,y,z=[[v for k,v in enumerate(vec) if all(states[g][k][a]for g in use)]for a in range(3)]
    assert H not in x and set(y)<=set(x)
    single=sum(sum(abs(i-j)for i,j in zip(v,H))==2 for v in x)
    rows.append([len(x),single,len(y),len(z),fp(x),fp(z)])
 return [len(vec),R,audit,rows]
def toys():
 assert interval([10],[2],[0])==(F(9,2),0,F(11,2),0)
 assert interval([10],[2],[2])==(F(7,2),0,F(4),1)
 assert interval([10],[2],[-2])==(F(6),1,F(13,2),0)
 assert costs([1,1],[1,1],1,False)==1
 assert costs([1,1],[1,1],3,False)==1
 assert costs([1,1],[1,1],4,False)==0
 assert costs([1,1,1],[1,2,1],4,True)==1
 assert costs([0,0,0],[0,0,0],0,False)==1
 count=0
 for h,e in [((1,2),(3,5)),((2,2,1),(4,5,3)),((2,1,3),(5,3,5)),((1,3,3),(1,1,1)),((1,1,3),(6,5,7))]:
  m=sum(h)-len(h)+1
  vec=list(compositions(sum(h),len(h)))
  for D in (True,False):
   for x,y in itertools.product([0,1],repeat=2):
    Q=(F(1),x,F(3),y)
    pts=[F(k,840)for k in range(840+1-x,2520+y)]
    # Dense rational grid contains every breakpoint for these toy sizes and an interior point in each adjacent pair.
    def dist(u,t):return tuple(int(abs(a-t*b)) if D else abs(a-t*b)for a,b in zip(e,u))
    B=[dist(h,t)for t in pts]
    O=[tuple(min(abs(a-t*b)for b in range(1,m+1))for a in e)for t in pts]
    if D:O=[tuple(map(int,v))for v in O]
    result=classify(h,e,Q,D,vec)
    for u,(d,g,k)in zip(vec,result):
     C=[dist(u,t)for t in pts]
     weak=all(a<=b for L,R in zip(C,B)for a,b in zip(L,R))
     assert d==(weak and all(L!=R for L,R in zip(C,B)))
     assert g==(weak and any(all(L[i]<R[i]for L,R in zip(C,B))for i in range(len(h))))
     assert k==(O==C);count+=1
    if e==(1,1,1):assert not any(v[2]for v in result)
 return count

def main():
 if not __debug__:raise SystemExit('Assertions required')
 if sys.argv[1:]==['--toys']:
  assert toys()==312
  print('PASS: 312 rational-grid comparisons and boundary tests')
  return
 if sys.argv[1:]not in (['--aggregates'],['--exact']):raise SystemExit('--toys | --aggregates | --exact')
 raw=Path(__file__).with_name('expected.jsonl').read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='77f35b1ba43d280e44589dba185e4afd8e01727cc6606c68e7c016fa01609bb7'
 N,R,audit,rows=json.loads(raw)
 assert len(list(compositions(21,5)))==N==4845
 assert R==[[16,3,0,38,7,1],[38,7,0,11,2,0]]
 assert audit==[[144,143,443,0,0],[1162,1162,1512,0,0]]
 assert len(rows)==18 and rows==rows[:3]*6
 assert rows[0][-2]==rows[0][-1]==rows[2][-2]
 if sys.argv[1:]==['--exact']:assert ser(solve())==raw
 print('PASS: number of compositions, dominance by target:',N,[v[:4]for v in rows[:3]])
if __name__=='__main__':main()

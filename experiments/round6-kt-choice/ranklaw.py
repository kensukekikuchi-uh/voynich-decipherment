"""Integer tied rank statistic; complete conditional null by finite generating functions."""
import hashlib,numpy as np,itertools,json,math,collections,functools,random
from fractions import Fraction
def pdist(scores,k):
 n=len(scores);h=collections.Counter(scores);r=0;mid={}
 for a,m in sorted(h.items()):
  mid[a]=2*r+m-1;r+=m
 ranks=tuple(mid[x]for x in scores)
 return ranks
@functools.lru_cache(maxsize=None)
def group(sorted_ranks,k):
 # Distribution over twice the number of positive>negative pairs + ties.
 n=len(sorted_ranks)
 opts=collections.Counter(sorted_ranks)
 carrier=[{0:1}]+[{}for _ in range(k)]
 for v,count in opts.items():
  nxt=[collections.defaultdict(int)for _ in range(k+1)]
  for c,rows in enumerate(carrier):
   for a in range(min(k-c,count)+1):
    mult=math.comb(count,a)
    for mass,num in rows.items():nxt[c+a][mass+v*a]+=num*mult
  carrier=nxt
 bins=carrier[k];total=math.comb(n,k)
 assert sum(bins.values())==total
 table=np.zeros(2*k*(n-k)+1,dtype=np.float64)
 for u,m in bins.items():
  idx=u-k*(k-1)
  assert 0<=idx<len(table)
  table[idx]=m/total
 assert abs(table.sum()-1)<1.e-10
 return table
def pairacc(scores,labels):
 u=[s for s,y in zip(scores,labels)if y];v=[s for s,y in zip(scores,labels)if not y]
 return sum(2*(a>b)+(a==b)for a in u for b in v)
def prep(scores,obs):
 cells=collections.defaultdict(list)
 for item,s in zip(obs,scores,strict=True):cells[item.cell].append((s,item.y,item.leaf,item.loc))
 runs=[]
 for w,c in cells.items():
  s,y,l,loc=map(list,zip(*c));n=len(y);k=sum(y)
  assert len(set(l))==1 or w==('single',)
  if k==0 or k==n:continue
  r=pdist(s,k)
  u=sum(a*b for a,b in zip(y,r))-k*(k-1)
  assert u==pairacc(s,y)
  v=k*(n-k);poly=group(tuple(sorted(r)),k)
  assert poly[u]>0
  runs.append((l[0]if w!=('single',)else'letter',u,v,r,k,poly))
 return runs
def law(runs,ratio):
 # Exact support, floating point sums. Ratio 3 gives 3:1 odds between score ranks 1 and 0.
 pmf=np.ones(1)
 for _,u,v,r,k,p in sorted(runs,key=lambda x:x[2]):
  z=p
  if ratio!=1:
   z=p*np.exp(np.log(ratio)*(np.arange(2*v+1)-v)/(2*(len(r)-1)))
   z=z/z.sum()
  pmf=np.convolve(pmf,z)
 total=sum(h[2]for h in runs)
 assert len(pmf)==2*total+1 and abs(pmf.sum()-1)<1e-7
 return pmf/pmf.sum()
def survival(p):
 W=(len(p)-1)//2
 part=np.bincount(abs(np.arange(len(p))-W),weights=p)
 return np.cumsum(part[::-1])[::-1].clip(0,1)
def distribution(runs,act):
 W=sum(h[2]for h in runs);p=law(runs,1);t=survival(p)
 scale=abs(np.arange(len(p))-W)
 low=int(np.flatnonzero(t<=.01+1e-15)[0])if np.any(t<=.01+1e-15)else W+1
 assert abs(float(np.dot(p,np.arange(len(p))))-W)<1e-7
 var=float(np.dot(p,scale**2))
 return dict(twoSidedP=float(t[abs(act-W)]),z=(act-W)/math.sqrt(var) if var>0 else None,threshold=low,closestBounds=[int(np.flatnonzero(p>0)[0]),int(np.flatnonzero(p>0)[-1])],conditionalVariance=var,
             power={str(u):float(law(runs,u)[scale>=low].sum())for u in (1,3,10)})
def nullDraw(runs,cutoff,seed=14110630):
 r=random.Random(seed);samples=[];W=sum(h[2] for h in runs)
 for j in range(1024):
  u=sum(sum(r.sample(z,k))-k*(k-1) for _,_,v,z,k,p in runs)
  samples.append(u)
 return dict(n=len(samples),extreme=sum(abs(u-W)>=cutoff for u in samples),meanAUC=(sum(samples)/len(samples)/(2*W))if W else None,sha=hashlib.sha256(json.dumps(samples).encode()).hexdigest())
def diagnose(runs,simulation=False):
 u=sum(h[1]for h in runs);v=sum(h[2]for h in runs)
 tab=collections.defaultdict(lambda:[0,0,0,0])
 for leaf,c,d,r,k,p in runs:
  a=tab[leaf];a[0]+=c;a[1]+=d;a[2]+=len(r);a[3]+=1
 d=distribution(runs,u)
 obs={leaf:dict(U2=a,pairs=b,N=n,nCells=y)for leaf,(a,b,n,y)in sorted(tab.items())}
 out=dict(cells=len(runs),N=sum(len(h[3])for h in runs),n1=sum(h[4]for h in runs),U2=u,pairs=v,AUC=u/(2*v)if v else None,leaves=obs,variableCells=sum(len(set(h[3]))>1 for h in runs),**d)
 useful=[h for h in runs if len(set(h[3]))>1]
 total=sum(h[2]for h in useful)
 out['variableAUC']=sum(h[1]for h in useful)/(2*total)if total else None
 if len(tab)>1:
  cuts=[(u-x)/(2*(v-y))for x,y,_,_ in tab.values()if v>y]
  out['leaveOneLeaf']=[min(cuts),max(cuts)]
  # Sign-flip reference over leaf-specific deviations; no independence claim.
  dev=[x-y for x,y,_,_ in tab.values()]
  counts={0:1}
  for b in dev:
   r=collections.defaultdict(int)
   for x,a in counts.items():r[x+b]+=a;r[x-b]+=a
   counts=r
  out['leafFlip']=sum(c for x,c in counts.items()if abs(x)>=abs(u-v))/(2**len(dev))
  out['byLeaf']=[sum(x>0 for x in dev),sum(x==0 for x in dev),sum(x<0 for x in dev)]
 if simulation:out['syntheticAlias']=nullDraw(runs,d['threshold'])
 return out
def brute():
 cnt=0
 for n in range(2,7):
  for s in itertools.product(range(3),repeat=n):
   for k in range(1,n):
    rank=pdist(s,k);p=group(tuple(sorted(rank)),k);b=np.zeros_like(p)
    for loc in itertools.combinations(range(n),k):
     y=[int(i in loc)for i in range(n)]
     u=sum(rank[i]for i in loc)-k*(k-1)
     assert u==pairacc(s,y);b[u]+=1
    assert np.max(np.abs(p-b/b.sum()))<1e-12
    cnt+=1
 # Independent product law for unequal margins under the conditional alternative.
 test=[]
 for s,k in [([0,1,1,2],2),([3,4,5],1),([2,2,2,4,4],3)]:
  rank=pdist(s,k);v=k*(len(s)-k)
  test.append(('x',0,v,rank,k,group(tuple(sorted(rank)),k)))
 for factor in (1,3,10):
  x=law(test,factor);b=np.zeros_like(x)
  for picks in itertools.product(*(list(itertools.combinations(z,k)) for _,_,v,z,k,p in test)):
   u=sum(sum(t)-h[4]*(h[4]-1)for t,h in zip(picks,test))
   b[u]+=factor**sum(sum(t)/(2*(len(h[3])-1))for t,h in zip(picks,test))
  assert np.max(np.abs(x-b/b.sum()))<1e-12
 return cnt
if __name__=='__main__':print(brute())


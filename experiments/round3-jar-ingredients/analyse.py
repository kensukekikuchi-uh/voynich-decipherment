"""Offline tests on fixed common-run matrices; no manuscript words or instructions required."""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import combinations,permutations
from functools import lru_cache
from math import factorial,prod
import random,json,statistics
B=Path(__file__).resolve().parent
def read(j):return json.loads((B/j).read_text())
def test(z,q=4):return z[0]>=q if q else z[1]==1
def mask(r,q=4):
 return sum((1<<j)*int(any(test(z,q) for z in a))for j,a in enumerate(r['match']))
def conv(a,b):
 d=Counter()
 for k,v in a.items():
  for i,j in b.items():d[k+i]+=v*j
 return d
@lru_cache(None)
def hist(m,limit=None):
 n=len(m)
 def score(perm):return sum((x>>j)&1 for x,j in zip(m,perm))
 d=Counter()
 for ix in permutations(range(n)):
  if limit and any(abs(limit[i]-limit[j])>1 for i,j in enumerate(ix)):continue
  d[score(ix)]+=1
 assert sum(d.values())==(factorial(n) if not limit else sum(d.values()))
 return score(range(n)),d
def pvalue(y,d):
 k=sum(v for i,v in d.items() if i>=y)
 n=sum(d.values());return k,n,k/n
def exact(data,q=4,limited=False):
 y=0;d=Counter({0:1});n=0;N=0;off=[];hits=[];allhits=[];areas={}
 for panel,rows in data.items():
  m=tuple(mask(r,q) for r in rows)
  for i,r in enumerate(rows):
   if m[i] & (1<<i):allhits.append([panel,r['id']])
  if len(rows)<2:continue
  v,z=hist(m,tuple(r['len']for r in rows)if limited else None)
  y+=v;d=conv(d,z);n+=len(rows);N+=sum(len(r['plants'])for r in rows)
  areas[panel]=[len(rows),v,sum(z.values())]
  for i,r in enumerate(rows):
   for j,plants in enumerate(r['match']):
    for k,a in enumerate(plants):
     if test(a,q):(hits if i==j else off).append([panel,r['id'],rows[j]['id'],rows[j]['plants'][k][0],a[0]])
 ge,total,p=pvalue(y,d)
 return dict(y=y,n=n,materials=N,n_all=sum(len(rs)for rs in data.values()),y_all=len(allhits),
  e=round(sum(k*v for k,v in d.items())/total,6),histogram={str(k):v for k,v in sorted(d.items())},
  ge=ge,total=total,p=round(p,8),matched=hits,off=off,allhits=allhits,areas=areas)
def exact_length_shuffle(data,K=9999,seed=152007):
 rng=random.Random(seed);tasks=[];score=0;variable=0;total=0
 for panel,rows in data.items():
  if len(rows)<2:continue
  buckets=defaultdict(list)
  for i,row in enumerate(rows):
   for j,(n,size)in enumerate(row['plants']):
    hit=sum(1<<z for z,r in enumerate(rows)if test(r['match'][i][j]))
    buckets[size].append((1<<i,hit));total+=1
  arr=[];init=0
  for pairs in buckets.values():
   x,y=map(list,zip(*pairs))
   if len(set(x))>1:variable+=len(x)
   if any(y):arr.append((x,y))
   for u,v in pairs:init|=u&v
  score+=init.bit_count()
  if arr:tasks.append(arr)
 histo=Counter()
 for _ in range(K):
  count=0
  for task in tasks:
   bits=0
   for slots,values in task:
    rng.shuffle(values)
    for a,b in zip(slots,values):bits|=a&b
   count+=bits.bit_count()
  histo[count]+=1
 ge=sum(v for i,v in histo.items() if i>=score)
 assert score==exact(data)['y']
 return dict(y=score,materials=total,variable=variable,N=K,seed=seed,ge=ge,p=(1+ge)/(K+1),
  e=round(sum(k*v for k,v in histo.items())/K,6),histogram={str(k):v for k,v in sorted(histo.items())})
def simulate(data,prob,K=4000,seed=682952):
 rng=random.Random(seed);tasks=[];n=0;eligible=0
 for rows in data.values():
  if len(rows)<2:continue
  for i,r in enumerate(rows):
   n+=1
   if r['injections']:
    eligible+=1;assert all(v&(1<<i)for b in r['injections']for v in b)
  tasks.append([(mask(r),r['injections'])for r in rows])
 success=0;tried=Counter();counts=Counter();scores=Counter()
 for _ in range(K):
  y=0;d=Counter({0:1});t=0
  for arr in tasks:
   z=[]
   for val,inj in arr:
    if inj and rng.random()<prob:
     val=rng.choice(rng.choice(inj));t+=1
    z.append(val)
   a,b=hist(tuple(z));y+=a;d=conv(d,b)
  p=pvalue(y,d)[2];passed=int(p<.05)
  success+=passed;tried[t]+=1;counts[t]+=passed;scores[y]+=1
 return dict(n=n,eligible=eligible,probability=round(prob,8),K=K,seed=seed,success=success,rate=success/K,
   avg_injections=round(sum(i*v for i,v in tried.items())/K,4),
   avg_hits=round(sum(i*v for i,v in scores.items())/K,4),by_injected={str(k):[v,counts[k]]for k,v in sorted(tried.items())})
def run():
 data=read('panel_data.json');ref=read('reference_data.json')
 base={s:{'main':exact(g),'jar_len':exact(g,limited=True),'plant_len':exact_length_shuffle(g)}for s,g in data.items()}
 for s,g in data.items():
  if '-' in s:continue
  d=base[s]
  for q in [0,3,5]:d['whole'if not q else str(q)]=exact(g,q=q)
  d['omit89v2']=exact({k:v for k,v in g.items()if k!='f89v2'})
  d['omit99']=exact({k:v for k,v in g.items()if not k.startswith('f99')})
 external={s:exact(g)for s,g in ref.items() if s not in ('tag','expansion_offsets')}
 external['three']=exact(ref['all'],q=3);external['five']=exact(ref['all'],q=5)
 cond={'none':0.,'half':.5,'all':1.}
 for cat in ['all','explicit','unexpanded','explicit_noexp','explicit_gloss']:
  p=external[cat];cond['as_'+cat]=p['y_all']/p['n_all']
 simulations={}
 for s in ['ZL','RF']:
  vals={}
  for prob in sorted(set(cond.values())):vals[prob]=simulate(data[s],prob)
  simulations[s]={k:vals[v]for k,v in cond.items()}
 return dict(reference=external,manuscript=base,simulation=simulations)
if __name__=='__main__':
 r=run();(B/'results.json').write_text(json.dumps(r,indent=1)+'\n')
 for k,v in r['reference'].items():print(k,'ALL',v['y_all'],v['n_all'],'P',v['y'],v['n'],v['e'],v['p'])
 for s,t in r['manuscript'].items():
  print(s,[(k,v['y'],v.get('n'),v['e'],v['p'])for k,v in t.items() if k in ['main','plant_len','jar_len']or s=='ZL'])
  if s=='ZL':print('correct',t['main']['matched'],'other',t['main']['off'])
 for s,t in r['simulation'].items():print(s,{k:(round(v['probability'],3),v['success'])for k,v in t.items()})

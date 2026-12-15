"""Exact label reassignment, counting distinct placements, not distinct string values."""
from itertools import combinations
from collections import Counter
from math import comb,factorial,prod
from pathlib import Path
import json
B=Path(__file__).resolve().parent
def partitions(idx,sz):
 if len(sz)==1:
  yield (tuple(idx),)
  return
 for a in combinations(idx,sz[0]):
  less=[v for v in idx if v not in a]
  for b in partitions(less,sz[1:]):
   yield (a,)+b
def exact(rows,role=1,feat=1):
 cats=sorted(set(r[0] for r in rows))
 v=[r[role][feat] for r in rows]
 real=[[i for i,r in enumerate(rows) if r[0]==a] for a in cats]
 sz=[len(a) for a in real]
 assert min(sz)>=2
 edges=[(i,j) for i,j in combinations(range(len(v)),2) if v[i]==v[j]]
 def count(part):
  return sum(sum(i in group and j in group for i,j in edges)for group in part)
 y=count(real);d=Counter(count(part)for part in partitions(list(range(len(v))),sz))
 n=sum(d.values());tot=sum(comb(i,2)for i in sz)
 assert n==factorial(len(v))//prod(factorial(i)for i in sz)
 mean=sum(k*m for k,m in d.items())/n
 assert abs(mean - len(edges)*tot/comb(len(v),2))<1e-9
 kept=sum(m for k,m in d.items() if k>=y)
 clusters=[[v[i] for i in z]for z in real]
 return {'group_sizes':sz,'tokens':clusters,'unique_per_group':[len(set(z)) for z in clusters],
 'agree_within':y,'pairs_within':tot,'agree_total':len(edges),'assignments':n,'ge':kept,
 'p_ge':round(kept/n,7),'null_mean':round(mean,5),'histogram':dict(sorted(d.items()))}
def run():
 x=json.loads((B/'compact.json').read_text())
 r={s:{'jars':exact(rows),'plant_controls':exact(rows,role=2)} for s,rows in x.items()}
 a=x['ZL']
 r['diagnostics']={'AB':exact([z for z in a if z[0]!='C']),'no_ornate':exact([z for z in a if z[1][0]!='f99v.1']),'head2':exact(a,feat=2),'last':exact(a,feat=3)}
 return r
if __name__=='__main__':
 r=run()
 (B/'results.json').write_text(json.dumps(r,indent=2)+'\n')
 for key,d in r.items():
  for k,v in d.items():
   print(key,k,v['unique_per_group'],v['agree_within'],v['pairs_within'],v['null_mean'],v['ge'],v['assignments'],v['p_ge'])

#!/usr/bin/env python3
"""Offline sanity check. No downloads or original manuscript text required."""
from pathlib import Path
import json,hashlib,itertools
import numpy as np
P=Path(__file__).resolve().parent
def read(k):return json.loads((P/(k+'.json')).read_text())
assert hashlib.sha256((P/'PLAN.md').read_bytes()).hexdigest()=='f5f07559dea385956a91b113f02e8c414ce67c13b01fd78009a66b9bb484dbfb'
x=read('pairs')
for g,n,a in [('zl_mask',31,.0500797),('zl_raw',10,.0260066),('three_mask',29,.0514359),('three_raw',10,.0243726)]:
 r=x['physical'][g];rates={t:u['rare']/u['n'] for t,u in r['page_counts'].items()}
 obs=[];off=[];dist=np.zeros(1)
 for s in r['retained']:
  pairs=s['leaf_spreads'];assert len(pairs)>=2
  m=np.array([[abs(rates[i]-rates[j]) for _,j in pairs] for i,_ in pairs])
  assert np.allclose(m,s['rate_difference'],atol=1e-6)
  obs.extend(m.diagonal());off.extend((m.sum(axis=1)-m.diagonal())/(len(m)-1))
  if n==10:dist=np.add.outer(dist,[m[np.arange(len(m)),p].sum() for p in itertools.permutations(range(len(m)))]).ravel()
 assert len(obs)==n and abs(np.mean(obs)-a)<1e-7
 assert abs(np.mean(off)-r['absolute_rate']['alternative_nonmatching'])<1e-7
 if n==10:
  assert len(dist)==14400 and abs((dist<=sum(obs)+1e-11).mean()-r['absolute_rate']['p_exact_lower'])<1e-7
for tag,rank,d in zip(['ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt'],[3,5,6],[8,10,26]):
 m=x['spout'][tag]['40'];assert m['spout_rank']==1 and m['permutation_rank']==rank
 u=read('direction')[tag]['40'];assert u['direction']['all5']['rank']==d and u['LF']['scores']==m['scores']
 assert u['LL']['spout_rank']==u['whole']['spout_rank']==1
assert read('hand')['comparisons']['other_pages_line12']['shape']['rank']==21
assert read('davis')['comparisons']['other_pages_line12']['default']['rank']==22
assert read('synthetic')['all']['correct_direction']==134
for name in ('kernels','davis','interior_raw'):
 with np.load(P/(name+'.npz'),allow_pickle=False) as z:
  assert len(z.files)>0
  if name=='interior_raw':assert len(set(z['raw']['page']))==33
  else:
   for k in z.files:
    v=z[k];assert np.isfinite(v).all()
    if not k.endswith('_bow'):assert v.shape[0]==v.shape[1]+1 and np.allclose(v[1:],v[1:].T)
a=read('corrections')['candidates'];b=read('wrong')
assert len(a)==12 and all(v['registered'] and v['scale']==1.25 for v in a.values())
assert set(a)==set(b['wrong']) and not any(v['registered'] for v in b['wrong'].values())
assert sum(map(bool,b['centered_boxes_on_queried_lines'].values()))==5
assert len(read('edge'))==15 and all(x['width']==1200 for x in read('edge').values())
assert read('influence')['groups']['zl_raw']['13_2']['similarity']==0
print('OK: 31 physical pairs, 14400 permutations for raw controls, 3 transcriptions, 23 hand panels, 12 registered / 0 wrong-page clips, 15 margin views.')


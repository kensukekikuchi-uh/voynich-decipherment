"""Check frozen positions, recompute, and directly enumerate 2,985,984 null assignments."""
from pathlib import Path
from collections import Counter
from itertools import product,permutations
from hashlib import sha256
from math import prod,factorial
import sys,json,os
from analyse import B,run,read
from postcheck import runpost

def checks(f):
 for s in (B/f).read_text().splitlines():
  h,n=s.split(None,1)
  assert sha256((B/n).read_bytes()).hexdigest()==h,n
def direct(z):
 scores=[];obs=0;n=0;f=0
 for k,g in z.items():
  if len(g)<2:continue
  n+=len(g);f+=sum(len(i['plants'])for i in g)
  assert all(len(i['match'])==len(g)and all(len(o)==len(j['plants'])for o,j in zip(i['match'],g))for i in g)
  row=[sum(any(w>=4 for w,eq in g[x]['match'][y]) for x,y in enumerate(ix))for ix in permutations(range(len(g)))]
  obs+=row[0];scores.append(row)
 d=Counter(sum(i)for i in product(*scores))
 assert (n,f,obs,sum(d.values()),sum(j for i,j in d.items()if i>=obs))==(24,89,2,2985984,2363904)
 return {str(k):v for k,v in d.items()}
def raw():
 from build_data import groups,read_labels,reduce,english,C,meta
 from positions import export
 assert export()==read('positions.json')
 assert meta==read('transcription_sources.json')
 d={s:read_labels(s)for s in meta}
 for s,z in d.items():
  for common in (False,True):
   take={key:w for key,w in z.items()if not common or all(j.get(key) for j in d.values())}
   out={k:reduce(rows,not common and s in ('ZL','RF')) for k,rows in groups(take).items()}
   assert out==read('panel_data.json')[s+('-joint'if common else '')]
  get=lambda k,n,t: ''.join(z.get((k,n,t),()))
  assert 'yteold'in get('f99r',45,'Lc') and get('f99r',26,'Lf')=='yteold'
 assert english()==read('reference_data.json')
 for m in read('zoom.json'):
  assert sha256((C/(m['name']+'.jpg')).read_bytes()).hexdigest()==m['sha256']
 print('OK: 4 original technical transcriptions + positions, Glasgow edition and expansion offsets, 5 Yale regions.')
if __name__=='__main__':
 assert __debug__,"Assertions required"
 checks('fixed.txt')
 if (B/'SHA256SUMS').exists():checks('SHA256SUMS')
 a=read('results.json')
 assert json.loads(json.dumps(run()))==a
 assert runpost()==read('postcheck.json')
 assert direct(read('panel_data.json')['ZL'])==a['manuscript']['ZL']['main']['histogram']
 assert a['reference']['all']['total']==(factorial(4)**4)*factorial(5)
 assert a['reference']['all']['ge']==10368
 assert a['reference']['only5']['ge']==169344
 assert a['reference']['explicit']['y_all']==5
 assert a['reference']['explicit_gloss']['y_all']==10
 assert all([u,45,19,26,6]in a['manuscript'][s]['main']['off'] for u in ['f99r']for s in ['ZL','RF','IT','VT'])
 print('OK: fixed inputs, observed and null scores, sensitivity and direct permutation checks.')
 if '--raw'in sys.argv:raw()

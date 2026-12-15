"""Offline audit of every count and frozen protocol; optional photo-cache integrity."""
from pathlib import Path
from collections import Counter
import sys,json,hashlib,os
from score import run,exact
B=Path(__file__).resolve().parent
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for l in (B/'fixed.txt').read_text().splitlines():
 a,b=l.split('  ');p=B/b
 if p.exists() or '..' not in b: assert h(p)==a
x=json.loads((B/'compact.json').read_text())
a=run()
assert json.loads(json.dumps(a))==json.loads((B/'results.json').read_text())
assert [len(x[s])for s in ('ZL','IT','VT','RF')]==[12,11,11,7]
for s,rows in x.items():
 assert len(set(r[1][0]for r in rows))==len(set(r[2][0]for r in rows))==len(rows)
 for g,j,k in rows:
  fb=lambda n: 0 if n==0 else 1 if n==1 else 2 if n<5 else 3
  assert fb(j[5])==fb(k[5]) and abs(j[4]-k[4])<=1
v=a['ZL']['jars']
assert v['unique_per_group']==[3,2,3]
assert sum(len(r)-max(Counter(r).values())for r in v['tokens'])==5
assert v['ge']==20070 and v['assignments']==34650 and v['agree_within']==5
assert sum(n for i,n in v['histogram'].items() if int(i)>=8)==1890
assert sum(n for i,n in v['histogram'].items() if int(i)>=9)==810
# artificial fixed but distinct heads and global common head
syn=[[g,[None,g]] for g in 'AAAABBBBCCCC']
assert exact(syn)['ge']==6
assert exact([[g,[None,'S']] for g in 'AAAABBBBCCCC'])['p_ge']==1
if '--cache' in sys.argv:
 C=Path(os.environ.get('JAR_CACHE','/tmp/voy_jars'))
 for file,n in [('cma.json',5),('cma_art.json',6),('vive_photos.json',2)]:
  j=json.loads((B/file).read_text());assert len(j)==n
  for o in j: assert h(C/o['name'])==o['sha256']
 r=json.loads((C/'CMAsearch.json').read_text())
 assert r['info']['total']==len(r['data'])==11
 assert {z['accession_number'] for z in r['data']if z['inscriptions']}=={'1996.298','1941.550','1965.553'}
print('observed, sensitivity, positive/negative and requested cache checks passed')

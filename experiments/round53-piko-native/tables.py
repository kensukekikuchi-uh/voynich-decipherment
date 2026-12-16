"""Assertions for numeric tables, robustness thresholds and source identities. No writes."""
from pathlib import Path
import hashlib, json, re, math, os
def get(k):
 return json.loads(Path(k+'.json').read_text())
def table(name, first):
 return [line.split('|')[1:-1]for line in Path(name+'.md').read_text().splitlines()if re.match(r'\|'+first+r'\|',line)]
def numbers(cells):
 return [int(s)for cell in cells for s in cell.replace(',','').split('/')]
r=get('rollup');u=r['original'];mixed=r['conditions'];c=get('conflicts')
rows=table('README','(ZL|IT|RF) [正逆]')
assert len(rows)==6 and len(set(a[0]for a in rows))==6
for name,*cells in rows:
 ed,direction=name.split();fixed=u[ed+'-S-'+('F'if direction=='正'else 'R')]
 a=fixed['Torat']
 assert numbers(cells)==[fixed['n'],fixed['known'],a['n_matched'],fixed['best'],a['hits'],fixed['WLC_best'],a['WLC_hits']]
rows=table('README','(ZL|IT|RF)')
assert sorted(a[0]for a in rows)==['IT','RF','ZL']
for ed,n,*cells in rows:
 assert n=={'ZL':'2の62乗','IT':'1','RF':'32'}[ed]
 assert numbers(cells)==[r['summary'][ed][k][0]for k in ('exact','min_hits','min_hits_masked')]
rows=table('METHOD','(ZL|IT|RF) (gii?|mii?)')
seen=set()
for q,fwd,rev in rows:
 for code,cell in zip(('F','R'),(fwd,rev)):
  key=q.replace(' ','-')+'-'+code
  assert key not in seen;seen.add(key)
  assert numbers([cell])==[mixed[key][name]for name in ('exact','min_hits','min_hits_masked')]
assert len(seen)==len(mixed)==24
rows=table('METHOD','RF-([gm]ii?)-[FR]')
assert sorted(a[0]for a in rows)==sorted(c)
for key,*cells in rows:
 a=c[key]
 assert numbers(cells)==[a['union_max'],a['lower'],len(a['terminals']),a['achieve_union'],a['true_max']]
 assert sum(math.factorial(x['free'])for x in a['terminals']if x['on_legal_parses']==a['union_max'])==a['achieve_union']
assert not r['published_adaptive_max']and all(not d['pubmax']for d in mixed.values())
diff=min(v['min_hits_masked']-v['exact']for v in mixed.values())
assert (diff,(diff+1)//2,(diff+3)//4)==(23,12,6)
assert u['ZL-S-F']['tied']==2880 and u['ZL-S-F']['unknown']==49 and u['ZL-S-F']['Torat']['WLC_row_min']==56
assert get('calendar')['actual']['Torat']['all']['matches']==2815
assert get('full')['actual']['Torat']['all']['matches']==1991
# Check inputs (including specific edition bytes except for Ramban, whose text array is pinned).
def sha(b):return hashlib.sha256(b).hexdigest()
src=get('SOURCES')
for k,s in src.items():
 t,f=k.split(':',1)
 if t=='R':
  p=Path(os.environ['VM_ROOT'])/f
  assert sha(p.read_bytes())==s['sha256']
 if t=='M':
  p=Path(os.environ['LEAF_CACHE'])/f
  if f=='hsearch5.json' and (p.with_name('han-Exodus.json')).is_file():p=p.with_name('han-Exodus.json')
  a=json.loads(p.read_text())['versions'][0]['text']
  assert sha(json.dumps(a,ensure_ascii=False,separators=(',',':')).encode())==s['hash_hebrew_json']
 if t=='C'and f.startswith('53'):
  p=Path(os.environ['VM_ASC'])/f
  assert sha(p.read_bytes())==s['raw_sha']
 if t=='W':
  p=Path(os.environ['VOY_SOURCE_DATA'])/f
  assert sha(p.read_bytes())==s['sha256']
print('Tables checked: 6 fixed + 3 edition summaries + 24 adaptive + 5 conflict cases. Counts and input checksums verified.')

"""Check frozen scope and checksums plus simple endpoint certificates."""
import json,hashlib,re
from pathlib import Path
import table as B
from locations import phrases
tab,loc,lat,img=[json.loads(Path(n+'.json').read_text())for n in ('table','locations','latin','images')]
assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()==Path('LOCK').read_text().split()[0]
for scope in ('literal','classes'):
 T=B.table(scope)
 # Prove impossibilities even without checking for full parses or unique inputs.
 AI=set().union(*map(set,T['I'].values()))
 AF=set().union(*map(set,T['F'].values()))
 AS=set().union(*map(set,T['S'].values()))
 for t in ['nenuphar','acorus','secacul','shaqaqul']:
  assert t not in AS
  if t in ['nenuphar','acorus']:assert all(not t.startswith(a)for a in AI)
  else: assert all(not t.endswith(a)for a in AF)
  assert not tab['rows'][scope]['globally_possible'][t]['n_surface']
 assert {n for n,row in tab['rows'][scope]['globally_possible'].items()if row['n_surface']}=={'secaculi'}
for name,pairs in {'f2r':('nenuphar',4,24),'f2v':('secacul',3,84),'f3r':('acorus',1,36)}.items():
 t,n,e=pairs
 assert len(tab['rows']['literal']['paths'][name]['alignments'][t]['missing_positions'])==n
 assert tab['rows']['envelope']['globally_possible'][t]['n_surface']==e
 assert any(tuple(map(str,(p['pb'],p['lb'])))==tuple(img[t.title()]['pb_lb'].split(':')) for p in lat['Abeng_SimplMed']['print']['attestations'][t])
 assert all(v['print']['counts']['secaculi']==0 for v in lat.values())
for e,r in loc.items():
 for key,p in r['locations'].items():
  assert not p['not_transcribed']
  for c in ['hard_comma_split','hard_comma_fused','unspaced_known','unspaced_possible']:assert p[c]['same']['n']==0,(e,key,c)
 for key,p in r['phrases'].items():
  if key!='f116v:anchor':
   assert not p['not_transcribed']and not p['all']['unspaced_possible'] and p['all']['comma_split']['longest']<=3 and p['all']['comma_fused']['longest']<=3
  elif e=='IT':assert p['not_transcribed']
  else:
   assert p['all']['unspaced_possible']==['f116v.1']and p['face']['comma_split']['full']==1
print('Verified: endpoint certificates; exact lexical/locative scope; printed Latin witnesses; f116v anchor.')

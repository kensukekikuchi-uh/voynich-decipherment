"""Offline archive tests and optional external-source regeneration."""
from common import *
import key,sys
def check_file(name):
 for line in Path(name).read_text().splitlines():
  expected,p=line.split(None,1)
  assert sha(Path(p))==expected,p
for n in ('LOCK','CAL-LOCK','FREQ-LOCK','SHA256SUMS'):check_file(n)
def get(p):return json.loads(Path(p).read_text())
d=get('key-results.json');a=get('key-counts.json');j=get('adjacency.json')['variants']['literal']['samples'];m=get('macer.json');f=get('frequency.json')
keys=[tuple(sorted(k.items()))for _,k in key.allkeys()]
assert len(keys)==len(set(keys))==576 and keys[0]==tuple(sorted(key.K0.items()))
for name,vals in a.items():
 assert len(vals)==576
 for idx,metric in enumerate(('one','any')):
  z=d['totals'][name][metric]
  assert z['observed']==vals[0][idx]
  assert z['ge_including_true']==sum(v[idx]>=vals[0][idx] for v in vals)
assert d['positive']['encodable']==sum(d['positive']['found_as'].values())==3928
assert d['totals']['pooled.Latin.test.encoded']['one']['ge_including_true']==1
assert {'aures','aurum'}<=key.expand(key.units('aary'))
assert 'taurus'not in key.expand(key.units('doaro'))
assert 'taurus'in key.expand(key.units('doary'))
for q,qty,pairs,det in [('Q20',(1631,73,128,117),(88,0),(2.328032,0,4)),('Q13',(781,41,76,194),(92,1),(.701164,0,3))]:
 n,one,any_,ge=qty;b=d['totals']['pooled.'+q+'.agree']
 assert sum(b[x]['observed']for x in ['one','many','zero'])==n
 assert b['one']['observed']==one and b['any']['observed']==any_ and b['one']['ge_including_true']==ge
 s=j[q];assert (s['both_known'],s['both_known_as_pair'])==pairs
 assert all(f[q+'.plain'][k]==v for k,v in m['literal'][q]['plain'].items())
 c=f[q+'.fine'];assert c['supported_pairs']==pairs[0] and (c['macer_mean'],c['macer_lo'],c['macer_hi'])==det
assert m['control_key']['one']['ge']==1
print('Bundled locks, 576 maps, ranks, examples, controls, and frequency sensitivity OK')
if '--external'in sys.argv:
 import macer,pairs
 sources()
 assert hashlib.sha256(json.dumps(macer.macer(),separators=(',',':')).encode()).hexdigest()=='74c8394a2191ece92a7418d6fd283e0c922be57f93a871c45192d9982765c3d3'
 # A rebuilt wiki HTML wrapper can change without changing the 2,269 parsed rows.
 macer.out=lambda name,v:out(name,{**v,'source':dict(v['source'],sha256_file=m['source']['sha256_file'])})
 import frequency
 key.score();pairs.main();macer.main();frequency.main()
 print('External-source aggregate regeneration OK')


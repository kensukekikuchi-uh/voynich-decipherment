"""Replay all geometric contrasts offline, optionally re-extract measurements from Ryan Allen's map and ZL3b."""
from score import *
from widths import vary
from completeness import completeness,compare
from extract import extract
import hashlib,sys
for t in Path('frozen.txt').read_text().splitlines():
 a,n=t.split();assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==a
x=json.loads(Path('results.json').read_text());assert x==all_tests()
z=json.loads(Path('completeness.json').read_text());assert z['tests']==compare(z['uncertain'])
w=json.loads(Path('widths.json').read_text());assert w==vary(z['uncertain'])
assert len(EQUAL)==12 and len(CONSERV)==7 and sum(map(len,STARS.values()))==324
assert sum(len(g) for g in LINES.values())==1080 and sum(bool(r[1]) for g in LINES.values()for r in g)==1074
for p,t in [('equal',(156,149,104,148)),('target',(52,51,11,21))]:
 a=x['main'][p]['association']
 assert tuple(a[k] for k in ('nstars','assigned','at_tag','at_or_one_off'))==t
assert sum(len(a) for a in z['uncertain'].values())==41
assert z['tests']['complete']['total_uncovered']==w['100']['uncovered']==18 and w['25']['uncovered']==12
if '--raw' in sys.argv:
 assert extract()==json.loads(Path('lines.json').read_text())
 assert completeness()==z['uncertain']
print('Verified: 324 stars, 1,080 P0 records, 1,074 measured row heights; main, sensitivity, missing-end and width results match.')

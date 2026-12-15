"""Offline evidence sanity checks. --external rebuilds outputs from the source files."""
import hashlib,json,sys,subprocess,itertools,math
from pathlib import Path
from fractions import Fraction
assert __debug__,'enable assertions'
base=Path(__file__).resolve().parent
def check(lock):
 for line in (base/lock).read_text().splitlines():
  h,f=line.split('  ',1)
  assert hashlib.sha256((base/f).read_bytes()).hexdigest()==h,f
check('SHA256SUMS')
check('LOCK')
read=lambda f:json.loads((base/(f+'.json')).read_text())
p=read('positions');e=read('exact');c=read('check')
assert p['yale']['size']==[7993,3828]
keys=['doary','dcholday','oalcheol','oly']
assert [p['visible_roles'][k]['locus']for k in keys]==['f68r3.'+n for n in ['11','10','12','22']]
assert [p['external'][n+'.txt']['exact_word_inputs']for n in ('ZL3b-n','IT2a-n','RF1b-e','RF1b-er','GC2a-n')]==[2,2,3,4,None]
assert p['external']['ZL3b-n.txt']['locations']['dcholday']['if_joined']==e['overlap']['dcholday']['output']
assert [e['overlap'][k]['choices_for_new_assignments']for k in keys]==[30,35,1050,1]
assert all(e['overlap'][k]['skel']==(k in keys[1:3])for k in keys)
assert e['assignments']['raw_assignment_denominator']==math.perm(35,6)*35**4
F=lambda v:Fraction(v['ratio'])
for k,v in e['scenarios'].items():
 alltargets=k.endswith('all');pooled=k.startswith('pooled')
 assert v['maximum_hits']==(4 if alltargets else 2)
 assert [v['individual'][m]['reachable']for m in keys]==[9 if pooled else 4,int(alltargets),int(alltargets),6 if pooled else 3]
 assert F(v['full'])==Fraction(int(alltargets),e['assignments']['raw_assignment_denominator'])
 assert c['exhaustive'][k]['joint']==int(alltargets)
 dist=[F(a)for a in v['exact_hits']]
 assert sum(dist)==1 and min(dist)>=0 and len(v['intersections'])==15
 # Recover intersection sums by moments rather than replaying inclusion-exclusion.
 for r in range(1,5):
  assert sum(math.comb(i,r)*d for i,d in enumerate(dist))==sum(F(a)for name,a in v['intersections'].items()if name.count('+')+1==r)
 for w in keys:
  d=c['exhaustive'][k]['constraint_failures'][w];rec=v['individual'][w]
  assert sum(d.values())==rec['targets'] and d.get('reachable',0)==rec['reachable']
 for w,n in v['intersections'].items():
  if '+'not in w:assert F(n)==F(v['individual'][w]['raw_conditional'])
assert F(e['authors_product_heuristic'])<F(e['scenarios']['role.all']['full'])
for k,v in c['random'].items():
 assert v['slot_hits']==[0,0,0,64]and v['by_hits']=={'0':999936,'1':64}and v['pooled_by_hits']=={'0':999863,'1':137}
assert Fraction(e['toy']['exact_ratios'][-1])>0
print('OK: physical slots, 4 x 15 joint constraints, overlaps, two MC final orders, checksums',flush=True)
if '--external' in sys.argv:
 for f in ('positions.py','exact.py','crosscheck.py'):
  subprocess.run([sys.executable,'-B',f],cwd=base,check=True,stdout=subprocess.DEVNULL)
  print('OK: reproduced '+f,flush=True)
 check('SHA256SUMS')

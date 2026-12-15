"""Check byte integrity and optionally rerun external witness comparisons. No network."""
import os,sys,json,hashlib,subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
if not __debug__:raise RuntimeError('run with asserts, not -O')
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check(n):
 for v in Path(n).read_text().splitlines():
  h,f=v.split('  ',1);assert digest(f)==h,(n,f)
for n in ['LOCK','LOCK2','LOCK3','LOCK4','SHA256SUMS']:check(n)
b=json.loads(Path('audit.json').read_text())
assert len(b)==8
assert all(x['held']['f76r']['word_hits']==0 and x['held']['f80v']['shape_hits']==1 and x['held']['f80v']['exact_hits']==0 for x in b.values())
assert all(sum(y['admitted']for y in b[ed+'_strict_bench']['fit']['training'].values())==1 for ed in ('ZL','IT'))
v=json.loads(Path('alt_results.json').read_text());assert len(v['key'])==12
for a in v['outcomes'].values():
 for z in a.values():
  assert not z['f23r']['outcome']['same_length']
  assert all(x['conflict_positions'] and not x['strict']for x in z['f65r']['outcome'])
if '--external' in sys.argv:
 for s in ['audit.py','alternate.py']:
  subprocess.run([sys.executable,'-B',s],check=True)
if '--images'in sys.argv:
 from PIL import Image
 z=json.loads(Path('image_readback.json').read_text())
 for q in z['images'].values():
  p=Path(os.environ['CHILD_IMAGES'])/q['name']
  assert digest(p)==q['sha256']
  x=Image.open(p);x.load();assert list(x.size)==q['size']
  print(p.name,x.size,'verified')
check('SHA256SUMS')
print('Verified',len(Path('SHA256SUMS').read_text().splitlines()),'listed research files')

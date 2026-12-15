"""Integrity and deterministic recomputation for this directory. No remote requests."""
import sys,os,json,tempfile,hashlib,subprocess
from pathlib import Path
if not __debug__:raise RuntimeError('Do not run with -O')
os.chdir(Path(__file__).resolve().parent)
def digest(p):
 return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def confirm(lock):
 for l in Path(lock).read_text().splitlines():
  h,p=l.split('  ',1);assert digest(p)==h,(p,lock)
def run(s,env):
 subprocess.run([sys.executable,'-B',s+'.py'],check=True,env=env,stdout=subprocess.DEVNULL)
 print('recomputed',s)
for f in ['LOCK','LOCK2','LOCK3','LOCK4','LOCK5','SHA256SUMS']:confirm(f)
extra='--external'in sys.argv
env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1', OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
if extra:run('extract',env)
for s in ['study','within','individual','readback']:run(s,env)
if extra:
 run('extend',env)
 with tempfile.TemporaryDirectory() as tmp:
  d=Path(tmp)
  q=json.loads(Path('image_key.json').read_text())
  # Simply group original scan ids by folio, without prior layout folder.
  scans={item['locus'].split('.')[0]:{'scan':item['scan']} for item in q['keys'].values()}
  (d/'geometry.json').write_text(json.dumps({'data':scans}))
  (d/'sources.json').write_text(json.dumps(q['sources']))
  run('images',dict(env,DAY_META=tmp,DAY_PLATE=tmp))
confirm('SHA256SUMS')
print('OK:', 'external text, data and image recomputation' if extra else 'bundled numerical tests and blind reading score; original sources not reopened')

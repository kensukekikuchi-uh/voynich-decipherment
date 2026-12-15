import hashlib,json,os,sys,subprocess
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def integrity(name):
 for row in Path(name).read_text().splitlines():
  a,b=row.split('  ',1)
  assert sha(b)==a,(name,b)
for name in ['LOCK','LOCK2','LOCK3','SHA256SUMS']:
 integrity(name)
x=json.loads(Path('input.json').read_text());y=x['files']
assert x['physical']['physical_line']==16 and x['physical']['n_body_lines']==45
assert y['H']['target']['false']['selected']==y['IT']['target']['false']['selected']
for k,f in [('H',(13,13,13)),('IT',(13,13,13)),('ZL',(12,10,14))]:
 a,b=y[k]['target']['false'],y[k]['target']['true']
 assert (a['n_slots'],a['n_clear'],b['n_slots'])==f
allh=y['H']['full_input_counts']['all_h']
assert (allh['strict_slots'],allh['wide_slots'])==(37042,37919)
if '--external' in sys.argv:
 subprocess.run([sys.executable,'-B','input_checked.py'],check=True)
if '--image' in sys.argv:
 from PIL import Image
 q=Path(os.environ['MAR_IMG'])
 assert sha(q)==x['physical']['sha']
 im=Image.open(q);im.load();assert list(im.size)==x['physical']['full_size']
 print('Yale image byte/size verified')
print('Verified',len(Path('SHA256SUMS').read_text().splitlines()),'files')

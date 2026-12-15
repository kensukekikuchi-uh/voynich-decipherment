"""Optional, non-destructive: download public inputs to a NEW folder."""
import argparse,subprocess,hashlib,os
from pathlib import Path
from paper import rows,digest
from plate import images
import json
a=argparse.ArgumentParser()
a.add_argument('directory')
a.add_argument('--visual',action='store_true')
o=a.parse_args()
base=Path(o.directory)
base.mkdir(parents=True,exist_ok=False)
def grab(url,h,out):
    out.parent.mkdir(exist_ok=True,parents=True)
    assert not out.exists()
    subprocess.run(['curl','-fLsS','--max-time','650','--retry','2','-o',str(out),url],check=True)
    got=hashlib.sha256(out.read_bytes()).hexdigest()
    if h:assert got==h,(url,got,h)
    print(out,got)
for s in Path('LOCK').read_text().splitlines():
    h,k=s.split()
    if k.endswith('.txt'):
        grab('https://www.voynich.nu/data/'+Path(k).name,h,base/k)
grab(json.loads(Path('settings.json').read_text())['url'],None,base/'conlan.html')
v=digest(rows(base/'conlan.html'))
assert v==Path('PAPER').read_text().splitlines()[0].split()[1],v
print('All 41 public lines match.',v)
if o.visual:
    for n,(id,h) in images.items():
        grab('https://collections.library.yale.edu/iiif/2/'+str(id)+'/full/full/0/default.jpg',h,base/(n+'.jpg'))


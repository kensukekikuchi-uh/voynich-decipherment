"""Generate a blind visual lower-margin set; no identity data on these JPEGs."""
from pathlib import Path
import json,hashlib,sys
from PIL import Image
src=Path(sys.argv[1]); dest=Path(sys.argv[2]);dest.mkdir(exist_ok=True,parents=True)
d=json.load(open(Path(__file__).with_name('locations.json')))
def sha(x):return hashlib.sha256(x).hexdigest()
keys=sorted([k for k in d if k[-1]=='v'],key=lambda s:sha(('MS408edge:20261215v1:'+s).encode()))
out=[]
for i,k in enumerate(keys):
 n=f'E{i+1:02d}'
 f=src/f'cw-{k}.jpg'
 if k=='v-31v':f=src/f'cw-{k}-region.jpg'
 assert f.is_file()
 im=Image.open(f).convert('RGB')
 if k.startswith('v-') and '-region' not in str(f):
  assert list(im.size)==d[k]['native']
  x,y,w,h=d[k]['region']
  im=im.crop((x,y,x+w,y+h))
 if im.width!=2000:im=im.resize((2000,round(im.height*2000/im.width)),Image.Resampling.LANCZOS)
 im.save(dest/(n+'.jpg'),quality=96,subsampling=0)
 out.append(dict(key=n,id=k,source=f.name,size=im.size,sha256=sha((dest/(n+'.jpg')).read_bytes())))
print(json.dumps(out,indent=2))

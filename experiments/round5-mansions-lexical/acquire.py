"""Reproduce the first-hand observations. No images/transcriptions are embedded in this distribution."""
from pathlib import Path
import os,json,hashlib,subprocess,sys,tempfile
cache=Path(os.environ.get('LUNAR_CACHE','/tmp/vm-units/manazil'))
sources={
 'bsb.json': ('https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00095113/manifest','d115f730520d404cbe7abc0a5590cbfc6479e5c962cce3b4e9e1d0939e963c49'),
 'm9v.jpg': ('https://api.digitale-sammlungen.de/iiif/image/v2/bsb00095113_00022/full/full/0/default.jpg','5186a015e58cda02097e2be107a9543659c20d021744d92274e579c182c2d3ab'),
 'min.jpg': ('https://www.moleiro.com/vista/estaticos/formateadas/moleiro.com-LF-4c8517ec4bd90_6.jpg','77615f7f7cd4fca23b18c2e5009253f6d027cccdf6aefa7cef639c85c5fa5c9c'),
 'ox27v.jpg':('https://iiif.bodleian.ox.ac.uk/iiif/image/fb979283-ab9f-4ed8-b7dc-fbd547311665/full/1500,/0/default.jpg','be7c177c1f56dbdd7819989d5d8ba6dadc8da2e9f898103d42df66fbff1fef6f')}
texts={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
'RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
def sha(x):return hashlib.sha256(x).hexdigest()
def get(name,url,digest,do_get=False):
 candidate=next((d/name for d in [cache,Path('..'),Path('../structure')] if (d/name).exists()),None)
 if candidate is None:
  if not do_get: raise RuntimeError("run python -B acquire.py to retrieve missing "+name)
  b=subprocess.check_output(['curl','-sSfL','--retry','1','--max-time','165',url])
  assert sha(b)==digest, f'{url} has changed'
  cache.mkdir(parents=True,exist_ok=True)
  candidate=cache/name
  with candidate.open('xb') as f:f.write(b)
 assert sha(candidate.read_bytes())==digest, f'{name} has changed'
 return candidate
def files(fetch=False):return {k[:2]:get(k,'https://www.voynich.nu/data/'+k,v,fetch) for k,v in texts.items()}
def check_lock():
 for name,digest in [('PLAN.md','53beef63fa4aca1d3133dc4807dc6d963d999804d5c040a8d4deecb9ba2de45d'),('WITNESS.md','3d3a0d7554d7b6d560fb8b15440c462a580dd184a2717ee8ca9f1bcef8f63eec')]:
  assert sha(Path(name).read_bytes())==digest
def plates():
 from PIL import Image
 import numpy as np, math
 from scipy.ndimage import map_coordinates
 for k,(url,h) in sources.items():get(k,url,h,True)
 m=json.loads((cache/'bsb.json').read_text())
 assert m['sequences'][0]['canvases'][21]['label']=='9v (0022)'
 assert m['sequences'][0]['canvases'][21]['images'][0]['resource']['@id']==sources['m9v.jpg'][0]
 assert any('Mondhäuser' in str(r['label']) and r['canvases'][0].endswith('/canvas/22') for r in m['structures'])
 p=Image.open(cache/'m9v.jpg')
 x,y=574.7/1075*5748,685.4/1075*5748
 s=1170
 q=np.asarray(p.crop((int(x)-s,int(y)-s,int(x)+s,int(y)+s)))
 h,w=310,1700
 o=Image.new('RGB',(w,h*4),'white')
 for i in range(4):
  t=np.linspace(i*math.pi/2-.014, (i+1)*math.pi/2+.014, w)
  r=np.linspace(721,1049,h)[:,None]
  u=s+r*np.sin(t)
  v=s+r*np.cos(t)
  pic=np.stack([map_coordinates(q[...,k], [v,u],order=1) for k in range(3)],axis=-1)
  o.paste(Image.fromarray(pic),(0,i*h))
 o.save(cache/"mring.png")
 
 p=Image.open(cache/"min.jpg")
 q=Image.new('RGB',(490,7*86),'white')
 for x in [0,1]:
  for y in range(7):
   l=1045-x*558;t=338+y*227
   q.paste(p.crop((l,t,l+83,t+220)).transpose(Image.Transpose.ROTATE_90),((1-x)*240,86*y))
 q.save(cache/"red2.png")
 
 print('MS. Clm 826 f.9v and BnF Suppl.turc 242 f.36r: working crops in',cache)
if __name__=='__main__':
 check_lock()
 if '--text-only' not in sys.argv:plates()
 if '--plates-only' not in sys.argv:print(files(True))


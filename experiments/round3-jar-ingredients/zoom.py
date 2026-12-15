from pathlib import Path
from PIL import Image
import os,json,hashlib,subprocess
from concurrent.futures import ThreadPoolExecutor
B=Path(__file__).resolve().parent;C=Path(os.environ.get('GLASGOW_CACHE','/tmp/voy_ing'))
C.mkdir(parents=True,exist_ok=True)
def fetch(args):
 name,img,x,y,w,h=args
 region=f'{x},{y},{w},{h}'
 url=f'https://collections.library.yale.edu/iiif/2/{img}/{region}/full/0/default.jpg'
 p=C/(name+'.jpg')
 if not p.exists():
  r=subprocess.run(['curl','-fsSL','--max-time','75','-o',str(p),url],capture_output=True)
  if r.returncode:
   print(name,r.stderr[:120]);return
 im=Image.open(p);im.verify()
 assert im.size==(w,h)
 return dict(name=name,url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
with ThreadPoolExecutor(3)as e:
 data=list(filter(bool,e.map(fetch,[('99r_up',1006246,155,110,2430,723),('99r_middle',1006246,135,1050,2400,650),
  ('99r_low',1006246,136,2510,690,800),('89r2',1006233,5020,1240,2700,1200),('88v',1006233,255,200,2200,3220)])))
for o in data:
 im=Image.open(C/(o['name']+'.jpg'));im.thumbnail((930,760));im.save(C/('preview_'+o['name']+'.jpg'),quality=93)
print([x['name']for x in data])
(B/'zoom.json').write_text(json.dumps(data,indent=2)+'\n')

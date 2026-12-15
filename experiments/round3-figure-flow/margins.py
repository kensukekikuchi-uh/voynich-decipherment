import json,subprocess,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
D=json.load(open('candidates.json'));from collect import CACHE
dest=CACHE;dest.mkdir(exist_ok=True,parents=True)
T=[('f2r',14,458,270,68,55),('f2r',15,364,385,156,112),('f11v',5,59,448,75,58),('f17r',13,126,25,232,53)]
def fetch(o):
 p,r,x,y,w,h=o; m=D[p]['width']/555.
 coords=','.join(str(round(n*m)) for n in (x,y,w,h));src=D[p]['source'].replace('/full/full/','/'+coords+'/full/');dst=dest/(p+'.'+str(r)+'.jpg')
 if not dst.exists():
  data=subprocess.check_output(['curl','-sfSL','--max-filesize','500000','--max-time','20','--retry','2',src])
  with dst.open('xb') as f:f.write(data)
 print(dst.name,src,Image.open(dst).size)
 return (p+'.'+str(r),{'source':src,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
with ThreadPoolExecutor(2) as t:
 dicts=dict(t.map(fetch,T))
Path('marginal_links.json').write_text(json.dumps(dicts,indent=1)+'\n')


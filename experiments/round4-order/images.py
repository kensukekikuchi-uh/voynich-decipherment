"""Fetch public medieval reference pages to a local cache; distribute provenance only."""
import concurrent.futures,json,hashlib,os,shutil,subprocess
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent
C=Path(os.environ.get('ORDER_CACHE','/tmp/voy_ord'))
C.mkdir(exist_ok=True,parents=True)
def dg(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fetch(p,url):
 if not p.exists():subprocess.run(['curl','-fsSL','--max-time','60','--retry','1',url,'-o',str(p)],check=True)
def load(c):
 name=c['label']
 url=c['images'][0]['resource']['@id']+'/full/1200,/0/default.jpg'
 p=C/(name+'.jpg')
 fetch(p,url)
 a=Image.open(p);assert a.width==1200
 size=a.size
 a.thumbnail((650,1040));a.save(C/('p'+name+'.jpg'),quality=94)
 return {'folio':name,'url':url,'size':size,'sha256':dg(p)}
if __name__=='__main__':
 p=C/'cam.json';url='https://cudl.lib.cam.ac.uk/iiif/MS-MAGDALENE-COLLEGE-PEPYS-01307'
 fetch(p,url)
 x=json.loads(p.read_text())
 pages=x['sequences'][0]['canvases'][104:117]
 assert pages[0]['label']=='51r'and pages[-1]['label']=='57r'
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  rows=list(pool.map(load,pages))
 print([z['folio']for z in rows])
 (ROOT/'sources.json').write_text(json.dumps(dict(manifest=url,digest=dg(p),catalogue='https://medieval.lib.cam.ac.uk/catalogue/Magdalene/MS-MAGDALENE-COLLEGE-PEPYS-01307',pages=rows),indent=1)+'\n')

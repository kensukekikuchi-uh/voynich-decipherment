"""Reads original scans. Optional public re-fetch, source hashes, preview scales for scoring."""
from pathlib import Path
import os,hashlib,subprocess,sys,json
from PIL import Image
D=Path(__file__).resolve().parent
C=Path(os.environ.get('ZM_CACHE','/tmp/voy_zm'));C.mkdir(parents=True,exist_ok=True)
fetch='--fetch' in sys.argv
def read(x):
 n=x.get('panel') or x.get('id')
 p=next((p for p in [C/(n+'w.jpg'),C/(n+'.jpg'),Path('/tmp/vm-units/raw')/(n+'.jpg'),Path('/tmp/voy_balnea')/('V'+n[1:]+'.jpg')] if p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256']),None)
 if p is None and fetch:
  p=C/(n+'w.jpg')
  subprocess.run(['curl','--fail','--max-time','225','--retry','2','-sSL',x['url'],'-o',str(p)],check=True)
 if p is None:raise FileNotFoundError(n)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],n
 a=Image.open(p);assert list(a.size)==x['size']
 if n in ['ca','tb','tc','wc']:
  a.thumbnail((660,900));a.save(C/('p'+n+'.jpg'),quality=94)
  print(n,a.size)
 else:
  if n in ['f75v','f77r','f77v','f80r','f82r','f82v','f84r']:
   top,bottom={'f75v':(.31,.55),'f82r':(.655,.90)}.get(n,(0,.205))
   r=a.crop((0,int(top*a.height),a.width,int(bottom*a.height)))
   r.thumbnail((960,400));r.save(C/('detail'+n+'.jpg'),quality=94)
  a.thumbnail((380,500));a.save(C/('p'+n+'.jpg'),quality=93)
for f in ['controls','yale']:
 j=json.loads((D/(f+'.json')).read_text())
 for x in j:read(x)
 print(f,len(j))

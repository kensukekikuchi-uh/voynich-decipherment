"""Public-domain Manfredus scans reproduced by Tricholome on Wikimedia Commons. No Gallica retrieval."""
from pathlib import Path
import os, json, hashlib, subprocess
from urllib.parse import quote
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
cache=Path(os.environ.get('MANUSCRIPT_CACHE','/tmp/voy_parallel'))
cache.mkdir(exist_ok=True,parents=True)
def get(k):
 name=f'BnF_Latin_6823,_f.0{k}.jpg'
 h=hashlib.md5(name.encode()).hexdigest()
 src='https://commons.wikimedia.org/wiki/File:'+quote(name)
 url=f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/'+quote(name)
 path=cache/('P'+k+'.jpg')
 if not path.exists():
  try:subprocess.run(['curl','-sSfL','--max-time','35','--output',str(path),url],check=True)
  except Exception as e:print(e);return
 print(k,Image.open(path).size,flush=True)
 return dict(key='P'+k,url=url,source=src,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':
 keys=['57v','58r']+[str(n)+s for n in range(59,64) for s in 'rv']
 with ThreadPoolExecutor(max_workers=2) as pool:r=[q for q in pool.map(get,keys) if q]
 Path('sources_bnf.json').write_text(json.dumps(r,indent=2))

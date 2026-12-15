"""Acquire list comparators and Yale originals from institutional sources. Verify all source hashes; cache separate from script folder."""
import json,os,hashlib,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
D=Path(os.environ.get('SIGN_DIR','/tmp/vm-units/sign'))
D.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def path(t):
 k=Path(os.environ.get('VM_INK','/tmp/vm-units'))/'raw'/(t+'.jpg')
 return k if t in ('f57v','f66r') and k.is_file() else D/(t+'.jpg')
def get(t,url):
 p=path(t)
 if not p.exists():
  data=subprocess.check_output(['curl','-LsSf','--max-time','490','--retry','1','--max-filesize','15000000',url])
  with p.open('xb') as f:f.write(data)
 im=Image.open(p);size=im.size;im.verify()
 return dict(url=url,sha256=sha(p),size=size)
FOOT={
'f57v':'2bf46dbeaaaab4a97075f46f503582da0eef2b352eb92277d7a3b6db1a3a0b8c',
'f66r':'47d6a239bb7dbdc8d5e1a2238f2e10cf533d8abb409338017761bd3aed0a7554'
}
def fetch():
 d={};todo={t:f'https://collections.library.yale.edu/iiif/2/{n}/full/full/0/default.jpg' for t,n in [('f57v',1006187),('f66r',1006192)]}
 todo.update({'fr'+k:'https://dl.ub.uni-freiburg.de/diglitData/image/hs458/1/'+k+'.jpg' for k in ['306r','306v','307v','308r','309v']})
 todo.update({'fr'+k+'h':'https://dl.ub.uni-freiburg.de/diglitData/image/hs458/4/'+k+'.jpg' for k in ['306r','306v']})
 with ThreadPoolExecutor(3) as ex:
  fut={t:ex.submit(get,t,url) for t,url in todo.items()}
  for t,j in fut.items():
   d[t]=j.result()
   if t in FOOT:assert d[t]['sha256']==FOOT[t]
   print(t,d[t]['size'])
 out=json.dumps(d,indent=1,sort_keys=True)+'\n'
 p=Path('sources.json')
 if p.exists() and not set(d).difference(json.loads(p.read_text())):assert p.read_text()==out
 else:p.write_text(out)
if __name__=='__main__':fetch()

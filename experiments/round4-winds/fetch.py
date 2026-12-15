import subprocess,json,hashlib,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
B=Path(__file__).resolve().parent; C=Path(os.environ.get('WIND_CACHE','/tmp/voy_winds'));C.mkdir(parents=True,exist_ok=True)
def dg(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def get(t):
 name,u=t;p=C/name
 if not p.exists():
  f=C/(name+'.part')
  k=subprocess.run(['curl','-fsSL','--max-time','175','--retry','1','-o',str(f),u],capture_output=True)
  if k.returncode:print('fail',name,str(k.stderr[:100]),flush=True);return
  f.replace(p)
 print(name,p.stat().st_size,flush=True);return dict(name=name,url=u,sha256=dg(p))

"""Retrieve museum open-access records and web-resolution reference photos."""
from pathlib import Path
import json,os,hashlib,subprocess
C=Path(os.environ.get('JAR_CACHE','/tmp/voy_jars'))
C.mkdir(exist_ok=True,parents=True)
def fetch(url,name):
 f=C/name
 if not f.exists():
  t=C/(name+'.part')
  q=subprocess.run(['curl','-fsSL','--retry','1','--max-time','45',url,'-o',str(t)],capture_output=True)
  if q.returncode:
   print('error',str(name),q.stderr[:70],flush=True);return
  t.replace(f)
 return dict(url=url,name=name,sha256=hashlib.sha256(f.read_bytes()).hexdigest())

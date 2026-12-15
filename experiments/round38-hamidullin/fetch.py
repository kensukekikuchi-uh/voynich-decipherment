"""Fetch published witnesses into the user's chosen working cache."""
import sys,os,urllib.request,hashlib
from pathlib import Path
base=Path(os.environ['VOY_MARG_DATA'])
base.mkdir(exist_ok=True,parents=True)
for line in Path('sources.txt').read_text().splitlines():
 kind,name,h,url=line.split()
 if kind=='visual' and '--visual' not in sys.argv:continue
 dst=base/name
 if not dst.is_file():
  req=urllib.request.Request(url,headers={'User-Agent':'Academic source comparison/1.0'})
  with urllib.request.urlopen(req,timeout=180) as r:data=r.read()
  if hashlib.sha256(data).hexdigest()!=h:raise ValueError('Different remote version for '+name)
  with dst.open('xb') as f:f.write(data)
 if hashlib.sha256(dst.read_bytes()).hexdigest()!=h:raise ValueError('Different local version for '+name)
 print('ok',name)

"""Compile public primary-source evidence, no author software executed."""
import sys,os,re,html,urllib.request,hashlib
from pathlib import Path
base=Path(os.environ['VOY_MARG_DATA'])
base.mkdir(exist_ok=True,parents=True)
for line in Path('sources.txt').read_text().splitlines():
 kind,name,h,url=line.split()
 if kind in ['visual','library'] and '--visual' not in sys.argv:continue
 dst=base/name
 dst.parent.mkdir(parents=True,exist_ok=True)
 if not dst.is_file():
  headers={'User-Agent':'Academic source comparison/1.0'}
  if kind=='library':
   req=urllib.request.Request(url,headers=headers)
   with urllib.request.urlopen(req,timeout=120) as r:page=r.read().decode()
   # The catalogue publishes a rotating hyperlink. Do not store the signed address.
   link=next(x for x in re.findall('href="([^"]+)"',page) if x.startswith('https://library.tipitaka.lk/library/') and '.pdf' in x.lower())
   headers['Referer']=url
   url=html.unescape(link)
  with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=180) as r:data=r.read()
  if hashlib.sha256(data).hexdigest()!=h:raise ValueError('Different remote version for '+name)
  with dst.open('xb') as f:f.write(data)
 if hashlib.sha256(dst.read_bytes()).hexdigest()!=h:raise ValueError('Different local version for '+name)
 print('ok',name)

"""Verify or fetch the selected official Yale images and the named dictionary and AVA records only."""
from pathlib import Path
import hashlib,sys,json,urllib.request,concurrent.futures as cf,os
H=Path(__file__).resolve().parent
D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def main():
 specifications=json.loads((H/'sources.json').read_text())
 specifications.update({'m16img/f'+k+'.jpg':v for k,v in json.loads((H/'yale.json').read_text()).items()})
 def do(x):
  name,s=x; path=D/name
  if not path.exists() and '--fetch' in sys.argv:
   req=urllib.request.Request(s['url'],headers={'User-Agent':'MS408 public-source verification'})
   with urllib.request.urlopen(req,timeout=180) as h:b=h.read()
   if hashlib.sha256(b).hexdigest()!=s['sha256']:raise ValueError('version mismatch: '+name)
   path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
  if hashlib.sha256(path.read_bytes()).hexdigest()!=s['sha256']:raise ValueError('version mismatch: '+name)
  return len(path.read_bytes())
 with cf.ThreadPoolExecutor(2) as jobs: lengths=list(jobs.map(do,specifications.items()))
 print(len(lengths),'verified public inputs;',sum(lengths),'bytes')
if __name__=='__main__':main()

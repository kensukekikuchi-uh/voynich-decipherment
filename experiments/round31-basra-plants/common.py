"""All source files are read only. Author Python code is data and never executed."""
from pathlib import Path
from collections import defaultdict,Counter
import sys,os,hashlib,re,json,zipfile
def digest(x): return hashlib.sha256(x).hexdigest()
def dump(x): print(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=1))
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
M=Path(os.environ['VOY_MARG_DATA'])
def verify(p,sha):
 h=digest(p.read_bytes());assert h==sha,(p,h)
def materialize(files):
 for label,path,sha,url in [line.split('\t') for line in Path('sources.tsv').read_text().splitlines() if line and not line.startswith('#')]:
  if label in files:
   verify(files[label]/path,sha)


"""Download pinned public files, but do not import or execute downloaded code.
Run python3 -B fetch.py core edition historical index paper yale map as required.
VM_ROOT = bundle root; VOY_MARG_DATA, VM_BS, VM_YALE, VM_GLYPH: respective caches.
"""
import hashlib,os,urllib.request,sys
from pathlib import Path
vars={'core':'VOY_MARG_DATA','edition':'VM_ROOT','historical':'VM_BS','paper':'VM_BS','index':'VM_BS','yale':'VM_YALE','map':'VM_GLYPH'}
def retrieve(opts):
 assert opts and set(opts).issubset(vars)
 for line in Path('sources.tsv').read_text().splitlines():
  if not line or line.startswith('#'):continue
  label,p,h,u=line.split('\t')
  if label not in opts:continue
  out=Path(os.environ[vars[label]])/p
  if out.exists():data=out.read_bytes()
  else:
   assert u.startswith('https://')
   with urllib.request.urlopen(u,timeout=190)as r:data=r.read()
  calc=hashlib.sha256(data).hexdigest()
  if h!=calc:
   if label!='index':raise ValueError(f'{p} changed: {calc}')
   print('Modern HTML differs. Only lexical.py can confirm unchanged content:',calc)
  if not out.exists():
   out.parent.mkdir(parents=True,exist_ok=True)
   with out.open('xb')as w:w.write(data)
  print(p,calc)
if __name__=='__main__':retrieve(sys.argv[1:])

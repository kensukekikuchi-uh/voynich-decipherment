"""Download solely the named public documents; do not execute contents; no changes to existing files."""
from pathlib import Path
import subprocess,sys,json,hashlib
here=Path(__file__).resolve().parent
def fetch(out):
 out=Path(out);out.mkdir(exist_ok=True,parents=True)
 for fn,x in json.loads((here/'manifest.json').read_text())['files'].items():
  assert Path(fn).name==fn
  url=x['url'];assert url.startswith(('https://www.ic.unicamp.br/~stolfi/EXPORT/00-EXPORT/98-12-28-interln16e6/','https://www.voynich.nu/data/','https://zenodo.org/api/records/17070155/files/'))
  file=out/fn
  if file.is_file():
   payload=file.read_bytes()
  else:
   payload=subprocess.check_output(['curl','--proto','=https','--proto-redir','=https','-fsSL','--max-time','180','--retry','2',url])
  assert hashlib.sha256(payload).hexdigest()==x['sha256'],fn
  if not file.exists():
   with file.open('xb') as stream:stream.write(payload)
  print('OK',fn)
if __name__=='__main__':fetch(sys.argv[1])

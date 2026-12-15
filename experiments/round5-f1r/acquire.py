"""Read approved public sources only. No cookies or API keys, no automatic quota retries. Python 3."""
import hashlib,json,sys
from pathlib import Path
from urllib.request import Request, urlopen
out=Path(sys.argv[1]); out.mkdir(exist_ok=True)
meta=json.loads(Path(__file__).with_name('inputs.json').read_text())
for name,entry in meta.items():
 if len(sys.argv)>2 and name not in sys.argv[2:]:continue
 dest=out/name
 if dest.is_file():
  data=dest.read_bytes()
 else:
  with urlopen(Request(entry['url'], headers={'User-Agent':'Academic source comparison/1.0'}), timeout=100) as r:
   data=r.read(entry['bytes']+1)
 if hashlib.sha256(data).hexdigest()!=entry['sha256']:
  raise ValueError(name+': unavailable or source changed, not saved; check archive or wait for quota recovery')
 if not dest.is_file():dest.write_bytes(data)
 print(name,len(data),'verified')


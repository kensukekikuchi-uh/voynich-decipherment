"""Retrieve fixed IIIF crops and research data by verified source URL; no personal/private services."""
import sys,hashlib,json
from urllib.request import Request,urlopen
from pathlib import Path
table=json.loads(Path(__file__).with_name("inputs.json").read_text())
out=Path(sys.argv[1]); out.mkdir(exist_ok=True)
for f,row in table.items():
 if len(sys.argv)>2 and row['section'] not in sys.argv[2:]:continue
 p=out/f
 if not p.is_file():
  with urlopen(Request(row['url'],headers={'User-Agent':'Academic source comparison/1.0'}), timeout=180) as r:
   data=r.read(row['size']+1)
 else:data=p.read_bytes()
 if hashlib.sha256(data).hexdigest()!=row['sha256']:raise ValueError(f+': changed or unavailable; not saved')
 if not p.is_file():p.write_bytes(data)
 print(f,len(data),'verified')


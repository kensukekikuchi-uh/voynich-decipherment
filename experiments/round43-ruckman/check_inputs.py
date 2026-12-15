"""Verify frozen local sources. Optional single public downloads: --fetch. No remote code."""
from pathlib import Path
import sys,hashlib,json,os,urllib.request,shutil
base=Path(os.environ['VOY_MARG_DATA'])
for name,item in json.loads(Path('inputs.json').read_text()).items():
 path=(base/name) if not name.startswith('../') else Path(name)
 if not path.exists() and '--fetch' in sys.argv and item.get('url'):
  path.parent.mkdir(exist_ok=True,parents=True)
  with urllib.request.urlopen(item['url'],timeout=120) as s, path.open('xb') as dest:shutil.copyfileobj(s,dest)
 assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256'],name
print('Verified inputs')

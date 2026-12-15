"""Check fixed public sources. Optional downloads, never replace an existing file."""
from pathlib import Path
import sys,hashlib,json,os,urllib.request,shutil
base=Path(os.environ['VOY_MARG_DATA'])
different=[]
for name,item in json.loads(Path('inputs.json').read_text()).items():
 path=base/name
 if not path.exists() and '--fetch' in sys.argv:
  path.parent.mkdir(exist_ok=True,parents=True)
  with urllib.request.urlopen(item['url'],timeout=120) as s:
   data=s.read()
  with path.open('xb') as f:f.write(data)
 if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:different.append(name)
if different:
 if '--allow-wrapper-change' in sys.argv and all(n.endswith('.html') for n in different):
  import select_inputs
  select_inputs.check()
 else:raise ValueError('Raw SHA256 changed: '+repr(different))
else:print('Verified 86 raw inputs')

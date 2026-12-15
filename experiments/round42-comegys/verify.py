import sys,subprocess,hashlib,json
from pathlib import Path
subprocess.run([sys.executable,'-B','check_inputs.py',*sys.argv[1:]],check=True)
for target in ('audit','matches','prospect','control'):
 raw=subprocess.check_output([sys.executable,'-B',target+'.py'])
 wanted=('counts' if target=='audit' else target)+'.json'
 assert Path(wanted).read_bytes()==raw,wanted
 print(wanted,hashlib.sha256(raw).hexdigest())

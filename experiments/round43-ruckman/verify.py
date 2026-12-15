"""Recreate every reported numeric result in a clean process. No network except explicit --fetch."""
import hashlib,pathlib,sys,os,subprocess
from pathlib import Path
env=dict(os.environ, PYTHONHASHSEED="0")
launcher=[sys.executable,'-B']
subprocess.run(launcher+['check_inputs.py']+(['--fetch'] if '--fetch' in sys.argv else []),env=env,check=True)
for name in ['proof','beam','trials','alternatives','witness','chain','documents','order']:
 output='main' if name=='beam' else name
 want=Path(output+'.json').read_bytes()
 got=subprocess.check_output(launcher+[name+'.py'],env=env)
 if got!=want:raise RuntimeError('Digest mismatch '+name+' '+str((hashlib.sha256(want).hexdigest(),hashlib.sha256(got).hexdigest())))
 print(output,'verified',flush=True)

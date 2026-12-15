"""Reproduce from source, without executing any downloaded code.
Run in an empty copy with the project scripts and lock files.
"""
from pathlib import Path
from urllib.parse import quote
from hashlib import sha256
import os,subprocess,sys
W='https://zenodo.org/records/21028499/files/'
root=Path(os.environ.get('VM_ROOT','..'))
def fetch(file,url,digest):
 f=Path(file)
 if not f.exists():
  if '--fetch' not in sys.argv: raise FileNotFoundError(f)
  b=subprocess.check_output(['curl','--proto','=https','--proto-redir','=https','-LfsS','--max-time','90',url])
  assert sha256(b).hexdigest()==digest,file
  f.parent.mkdir(parents=True,exist_ok=True)
  f.write_bytes(b)
 assert sha256(f.read_bytes()).hexdigest()==digest,f
if __name__=='__main__':
 fetch(root/'structure/IT2a-n.txt','https://www.voynich.nu/data/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')
 for n,o,d in [
    ('Eva_Rules_v2_2.txt','key22.txt','1aa11c0343b108e89c0b5c0f564d7dfa438bf519ab0396ad3d4f433ff545f041'),
    ('VM Full Decoder.csv','decoded.csv','92f9a987b5db8b5f28f532527faa9dc60f241cc2ff520331b1823f34d16a0d53'),
    ('perplexity_independent_decoder.py','reference-unexecuted.txt','1ef858928923898c624352c1a9ce387da3adfbcda4488201796d9e471491c43c'),
    ('README.md','upstream.md','f334216456b0bf83a6004377a7097eff236011dd013312a8211bbe78bafa3412'),
    ('greek_check_stats_bi.py','stats-unexecuted.txt','eb311a7487b89314899d693751bb247347adabe0668c13e002f32384353db2e4')]:
  fetch(o,W+quote(n)+'?download=1',d)
 print('validated exact public inputs')
 from decode import validate
 import comparison,inverse,supplement,json
 assert validate()==11
 for x in [comparison,inverse,supplement]:
  got=json.dumps(x.run(),sort_keys=True,ensure_ascii=False,indent=2)+'\n'
  assert got==Path(x.__name__+'.json').read_text(),x.__name__
  print(x.__name__,sha256(got.encode()).hexdigest())


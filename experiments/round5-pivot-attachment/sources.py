#!/usr/bin/env python3
from pathlib import Path
from hashlib import sha256
import subprocess, json, argparse, os
p=Path(__file__).resolve().parent
a=argparse.ArgumentParser()
a.add_argument('--fetch',action='store_true')
a.add_argument('--essential',action='store_true',help='skip optional source overview images')
args=a.parse_args()
essential={'yale70r-layout.jpg','yale70v1-full.jpg','yale57v-full.jpg','yale57r-full.jpg','chantilly-f11v-layout.jpg','chantilly-f11r-layout.jpg','chantilly-f11r-locus.jpg'}
(p/'inputs').mkdir(exist_ok=True)
for item in json.loads((p/'sources.json').read_text()):
 f=item['file']
 if args.essential and f not in essential: continue
 dest=p/'inputs'/f
 if not dest.is_file() and args.fetch:
  tmp=dest.with_suffix('.download')
  subprocess.run(['curl','--fail','--location','--silent','--show-error','--retry','3','--connect-timeout','20','--max-time','120',item['url'],'-o',str(tmp)],check=True)
  if sha256(tmp.read_bytes()).hexdigest()!=item['sha256']:
   raise ValueError(f'checksum mismatch for freshly retrieved {f}, retained as {tmp}; image provider may have changed encoding')
  os.replace(tmp,dest)
 if not dest.is_file():
  raise FileNotFoundError(f'{dest}: pass --fetch or get files from public URLs in sources.json')
 if sha256(dest.read_bytes()).hexdigest()!=item['sha256']:
  raise ValueError(f'checksum mismatch for {f}')
 print('ok',f)

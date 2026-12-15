#!/usr/bin/env python3
from pathlib import Path
from hashlib import sha256
import subprocess, json, argparse, os
p=Path(__file__).resolve().parent
a=argparse.ArgumentParser()
a.add_argument('--fetch',action='store_true')
a.add_argument('--essential',action='store_true',help='skip optional source overview images')
args=a.parse_args()
essential={'wellcome-01.jpg','wellcome-06.jpg','wellcome-07.jpg','wellcome-08.jpg','wellcome-09.jpg','wellcome-16.jpg','wellcome-17.jpg','wellcome-18.jpg','wellcome-19.jpg','carey2.jpg','carey4.jpg','carey5.jpg','carey6.jpg','carey7.jpg','native-q9-67r.jpg','native-q9-68v.jpg','native-q14-85r1.jpg','native-q14-86v3-86v5.jpg'}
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

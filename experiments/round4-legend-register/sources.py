from pathlib import Path
import argparse,hashlib,json,subprocess
HERE=Path(__file__).resolve().parent
S=json.loads((HERE/'sources.json').read_text())
def data(name, fetch=False):
 desc=S[name]; q=HERE/'inputs'/name
 if not q.exists() and fetch:
  q.parent.mkdir(exist_ok=True); x=subprocess.check_output(['curl','-fsSL','--max-time','120','--retry','2',desc['url']]);
  if hashlib.sha256(x).hexdigest()!=desc['sha256']: raise ValueError(f'input changed: {name}')
  q.write_bytes(x)
 x=q.read_bytes()
 if hashlib.sha256(x).hexdigest()!=desc['sha256']: raise ValueError(f'input changed: {name}')
 return x
if __name__=='__main__':
 p=argparse.ArgumentParser()
 p.add_argument('--fetch',action='store_true')
 p.add_argument('--images',action='store_true')
 p.add_argument('--manifest',action='store_true')
 a=p.parse_args()
 for n,d in S.items():
  if a.manifest:print(d['sha256'],d['url'])
  elif a.images or not n.endswith('.jpg'): data(n,a.fetch);print('OK',n)

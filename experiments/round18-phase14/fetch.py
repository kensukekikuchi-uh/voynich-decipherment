"""Check primary files or fetch missing ones from public repositories. No repository code or translated data."""
import argparse,hashlib,json,subprocess
from pathlib import Path
def fetch(root,download=False,include_photos=False):
    for k,spec in json.loads(Path('inputs.json').read_text()).items():
        if not include_photos and not k.endswith('-n.txt'):continue
        f=root/k
        if not f.exists() and download:
            b=subprocess.check_output(['curl','-fsSL','--retry','3',spec['url']])
            if hashlib.sha256(b).hexdigest()!=spec['sha256']:raise RuntimeError('different version '+k)
            root.mkdir(exist_ok=True,parents=True)
            f.write_bytes(b)
        if hashlib.sha256(f.read_bytes()).hexdigest()!=spec['sha256']:raise RuntimeError(k)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('data',type=Path)
    p.add_argument('--download',action='store_true')
    p.add_argument('--all',action='store_true')
    a=p.parse_args()
    fetch(a.data,a.download,a.all)
    print('Input checksums verified.')

"""Cache the public inputs only; no third-party scripts are imported or executed."""
from pathlib import Path
from hashlib import sha256, sha1
from tempfile import TemporaryDirectory
import argparse, json, subprocess

MANIFEST = json.loads(Path(__file__).with_name('manifest.json').read_text(encoding='utf8'))

def verify(path, spec):
    data = path.read_bytes()
    if len(data) != spec['size'] or sha256(data).hexdigest() != spec['sha256']:
        raise ValueError('Byte mismatch: '+path.name)
    if 'blob' in spec and sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest() != spec['blob']:
        raise ValueError('Git blob mismatch: '+path.name)
    return data

def run(directory, online=False):
    if online:
        directory.mkdir(parents=True, exist_ok=True)
    for name, spec in MANIFEST.items():
        path = directory/name
        if not path.exists() and online:
            print(name,flush=True)
            with TemporaryDirectory(dir=directory) as tmp:
                new = Path(tmp)/name
                subprocess.run(['curl','--proto','=https','--proto-redir','=https',
                                '--fail','--silent','--show-error','--location',
                                '--max-time','360','--retry','3','--output',str(new),spec['url']],check=True)
                verify(new,spec)
                new.rename(path)
        verify(path,spec)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('directory',type=Path)
    ap.add_argument('--download',action='store_true',help='fetch missing public files from manifest')
    args=ap.parse_args()
    run(args.directory,args.download)
    print('verified',len(MANIFEST))

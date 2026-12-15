"""Optional public file retrieval; no login, API key, or execution of downloaded programs."""
from pathlib import Path
from hashlib import sha256
from tempfile import TemporaryDirectory
from html import unescape
import argparse,json,subprocess,zipfile
HERE=Path(__file__).resolve().parent
def article(f):
    return unescape(f.read_text(encoding='utf8').split('class="plain notranslate">',1)[1].split('</div>',1)[0])
BOOKS='MAT JER PSA MAL REV'.split()
def usfm(f):
    with zipfile.ZipFile(f) as z:
        assert all(a.file_size<12_000_000 for a in z.infolist())
        res={a[3:6]:z.read(a).decode('utf8') for a in z.namelist() if a[3:6] in BOOKS and a.endswith('.usfm')}
        assert sorted(res)==sorted(BOOKS)
        return res
def digest(f):
    b=f.read_bytes()
    if f.name in ['a1','a2']:
        b=article(f).encode()
    if f.name=='latin':
        b=json.dumps(usfm(f),sort_keys=True,ensure_ascii=False).encode()
    return sha256(b).hexdigest()
def run(dir,download=False):
    specs=json.loads((HERE/'manifest.json').read_text())
    if download:dir.mkdir(exist_ok=True,parents=True)
    for name,meta in specs.items():
        dst=dir/name
        if download and not dst.exists():
            with TemporaryDirectory(dir=dir) as tmp:
                f=Path(tmp)/name
                subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','90','--max-filesize','25000000','--retry','1','--output',str(f),meta['url']],check=True)
                if digest(f)!=meta['canonical_sha256']:raise ValueError('Unexpected edition '+name)
                f.rename(dst)
        if digest(dst)!=meta['canonical_sha256']:raise ValueError('Unexpected version '+name)
    return len(specs)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('directory',type=Path)
    ap.add_argument('--download',action='store_true')
    args=ap.parse_args()
    print('Verified files:',run(args.directory,args.download))

"""Run the statistical and optional visual replicas on verified public inputs.
No network access unless --download; creates only the specified directory and its children.
Does not overwrite existing inputs. Source files excluded from published bundle."""
import sys,os,shutil,hashlib,subprocess,argparse,urllib.request
from pathlib import Path
args=argparse.ArgumentParser()
args.add_argument('work',type=Path)
args.add_argument('--download',action='store_true')
args.add_argument('--images',action='store_true')
a=args.parse_args();here=Path(__file__).resolve().parent;work=a.work.resolve()
if work==here or work in here.parents:raise ValueError('Choose a fresh output directory')
dst=work/'case';dst.mkdir(parents=True,exist_ok=True)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for line in (here/'sources.txt').read_text().splitlines():
    tag,name,h,url=line.split()
    if tag=='visual' and not a.images: continue
    path=work/name;path.parent.mkdir(parents=True,exist_ok=True)
    if not path.is_file():
        if not a.download:raise FileNotFoundError(path)
        res=urllib.request.Request(url,headers={'User-Agent':'MS408 source check/1.0'})
        with urllib.request.urlopen(res,timeout=75) as resp: b=resp.read()
        if hashlib.sha256(b).hexdigest()!=h: raise ValueError('not the pinned edition: '+url)
        with path.open('xb')as f:f.write(b)
    assert digest(path)==h,name
for fn in ('test.py','hub.py','extra.py','blind.txt','frames.txt','hubs.json','endings.py','montage.py'):
    path=dst/fn
    if not path.exists():shutil.copy(here/fn,path)
    assert digest(path)==digest(here/fn)
def run(f,expected,*arguments):
    b=subprocess.check_output([sys.executable,'-B',f,*arguments],cwd=dst,
            env={**os.environ,'VOY_MARG_DATA':str(work)})
    if b!=(here/expected).read_bytes():raise ValueError(expected+' differs')
    print(expected,'OK')
run('test.py','results.json')
run('hub.py','hubs.json')
run('extra.py','extra.json')
if a.images:
    import tempfile
    with tempfile.TemporaryDirectory(dir=dst)as tmp:
        for f,x,src,h in [('montage.py','frames.txt',work/'images/f58r.jpg','4c68fe1f1a5daead7a3d394e6399a8b701e8486e63f3de722c33bb34c6c86622'),
                           ('endings.py','endings-key.txt',work/'images','a74d6bba8f2e593d2a2885d80ca9116fa15e829cb2b188f010dbec9a5cde8448')]:
            img=Path(tmp)/(f+'.png');run(f,x,src,img)
            print(f,'PNG SHA256',digest(img),'same' if h==digest(img)else 'differs; check Pillow / font / JPEG build')
            saved=work/img.name
            if not saved.exists():shutil.copy(img,saved)

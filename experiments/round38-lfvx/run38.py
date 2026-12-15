"""Run from the frozen bundle. argv[1] = input folder made by fetch38.py,
--complete repeats slow individual and independent enumerations; --map
forces the original Ryan Allen map to re-select image control coordinates."""
import sys,json,hashlib,os,subprocess,tempfile
from pathlib import Path
folder=Path(sys.argv[1]).resolve()
os.environ.update(VM_ROOT=str(folder),VM_LATIN=str(folder),LF_PHOTO=str(folder),LF_ART=str(folder/'v38art.html'),
                  LF_78R=str(folder/'f78r.jpg'),LF_80=str(folder/'f80v.jpg'),LF_MAP=str(folder/'glyph.zip'),
                  OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONHASHSEED='231')
tests=[('norm','norm'),('norm2','norm2'),('checks38','checks'),('groups38','groups'),('iv38','slots'),
       ('why38','witness'),('trial38','known'),('audit38','audit')]
if Path(os.environ['LF_ART']).is_file():tests.extend([('body38','body'),('compare38','compare'),('symmetry38','symmetry')])
if '--complete'in sys.argv:tests.append(('fast38','fast'))
def get(file,*args):return subprocess.check_output([sys.executable,'-B',file+'.py',*args])
for file,name in tests:
    out=get(file)
    assert out==Path(name+'.json').read_bytes(),file
    print(file,'stable',flush=True)
with tempfile.TemporaryDirectory()as tmp:
    d=Path(tmp)
    if (folder/'f78v.jpg').is_file():
        opts=['--map']if '--map'in sys.argv else []
        print(get('replay38',d/'img',*opts).decode(),end='',flush=True)
    if '--complete'in sys.argv:
        get('peer38',d/'data')
        out=get('lfv-crosscheck',d/'data')
        assert out==Path('lfv-crosscheck-output.txt').read_bytes()
        print('crosscheck stable')

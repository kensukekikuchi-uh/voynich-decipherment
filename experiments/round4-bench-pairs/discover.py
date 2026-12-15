from pathlib import Path
from PIL import Image
from hashlib import sha256
import os,sys,subprocess,json
q=os.environ.get('BENCH_CACHE','/tmp/voy_bench');C=Path(q);C.mkdir(exist_ok=True,parents=True)
y=C/'f67v.jpg'
if '--fetch' in sys.argv and not y.exists():
 subprocess.run(['curl','-fsSL','--max-time','200','--retry','2','https://collections.library.yale.edu/iiif/2/1006195/full/full/0/default.jpg','-o',str(y)],check=True)
if not y.exists():y=Path('/tmp/voy-fold/1006195-full.jpg')
assert sha256(y.read_bytes()).hexdigest()=='4799e8ebd8d968ea28dae919cfb86065566662b4e77c8b429d12e3e6e685638b'
a=Image.open(y)
def clip(n,box,limit=None):
 b=a.crop(box)
 if limit:b.thumbnail((limit,limit*2))
 b.save(C/(n+'.png'))
clip('right',(2570,0,5059,3300),670)
clip('se-label',(2150,2410,2430,2545))
clip('right-bottom',(2600,2310,4380,3170),980)
def rotate(n,box,angle,scale=1):
 b=a.crop(box)
 b=b.rotate(angle,resample=Image.Resampling.BICUBIC,expand=True)
 if scale>1:b=b.resize((int(b.width*scale),int(b.height*scale)),Image.Resampling.NEAREST)
 b.save(C/(n+'.png'))
rotate('lower-detail',(3770,2670,4040,2820),168,2)
rotate('lower-order',(3130,2470,4440,2875),180,1)
rotate('se-zoom',(2150,2410,2430,2545),-4,2)

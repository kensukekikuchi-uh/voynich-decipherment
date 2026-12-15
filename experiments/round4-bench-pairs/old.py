"""Supplementary 2004 digitization tiles. No web code required."""
from pathlib import Path
from hashlib import sha256
from PIL import Image
from subprocess import check_output
import os,re,sys
C=Path(os.environ.get('BENCH_CACHE','/tmp/voy_bench'));C.mkdir(exist_ok=True,parents=True)
def get(f,url,h,local=None):
 p=C/f
 if p.exists():b=p.read_bytes()
 elif local and local.exists():b=local.read_bytes()
 elif '--fetch' in sys.argv:
  b=check_output(['curl','-fsSL','--max-time','60','--retry','2',url]);assert sha256(b).hexdigest()==h
  with p.open('xb')as fh:fh.write(b)
 else:raise FileNotFoundError(f)
 assert sha256(b).hexdigest()==h,f
 return b
def tile(y,x,h):
 from io import BytesIO
 t=get(f'old-5-{y}-{x}.webp',f'https://voynich.jasondavies.com/f67v2_f67v1/5/{y}/{x}.webp',h)
 return Image.open(BytesIO(t))
a=tile(16,22,'96cdbd7167f5139874de7668cc92830e8263dc9de4f42d24f248ea0b2c201933')
b=tile(14,12,'7488a806c37db1d53bebb0bdb39768e8c8b6690cd56e9daf319e60788fbf01f9')
a=a.rotate(180);a=a.crop((0,52,192,230));b=b.crop((0,76,192,256))
for t,n in ((a,'oldA'),(b,'oldB')):t.resize((t.width*3,t.height*3),Image.Resampling.NEAREST).save(C/(n+'.png'))
g=get('GC2a-n.txt','https://www.voynich.nu/data/GC2a-n.txt','b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f',Path(__file__).resolve().parent.parent/'calendar/GC2a-n.txt')
for k,w in zip(('f67v1.9','f67v2.22','f88v.2','f99r.27'),('oHosap','oh1os,ap','1coK9','1cok19')):
 assert re.findall('^<'+re.escape(k)+r',.L.>\s*(\S+)',g.decode('latin1'),re.M)==[w]
 print(k,w)

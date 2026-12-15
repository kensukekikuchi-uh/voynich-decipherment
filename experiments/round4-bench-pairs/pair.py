from pathlib import Path
from PIL import Image
from hashlib import sha256
import os,sys,subprocess
C=Path(os.environ.get('BENCH_CACHE','/tmp/voy_bench'));C.mkdir(exist_ok=True,parents=True)
def data(n,u,h):
 p=C/(n+'.jpg')
 if '--fetch'in sys.argv and not p.exists():
  subprocess.run(['curl','-fsSL','--max-time','200','--retry','2','https://collections.library.yale.edu/iiif/2/'+u+'/full/0/default.jpg','-o',str(p)],check=True)
 if not p.exists():p=Path('/tmp/voy_ing')/(n+'.jpg')
 assert sha256(p.read_bytes()).hexdigest()==h,n
 return Image.open(p)
f=data('88v','1006233/255,200,2200,3220','2de696f6ae47e2bc0c7618096cc9675ad9afd2e95c0a5bea1815db31de585420')
g=data('99r_middle','1006246/135,1050,2400,650','a8ca78002a42908da9e1066de935330e156d4da91e2ff7f7016149b2e79d4a0a')
for p,n in [(f.crop((0,0,2200,840)),'f'),(g,'g')]:
 p=p.copy();p.thumbnail((940,520));p.save(C/(n+'.png'))
for t,n,b in [(f,'88v-detail',(770,137,1040,290)),(g,'99r-detail',(2010,47,2270,160))]:
 z=t.crop(b);z.resize((z.width*2,z.height*2),Image.Resampling.NEAREST).save(C/(n+'.png'))

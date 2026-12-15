from pathlib import Path
import concurrent.futures,json,subprocess,sys
D=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/8932-atlas');D.mkdir(parents=True,exist_ok=True);B=D/'atlas';B.mkdir(exist_ok=True)
manifest=D/'b20605389.json'
if not manifest.exists(): subprocess.run(['curl','-fLsS','--max-time','25','https://iiif.wellcomecollection.org/presentation/v2/b20605389','-o',str(manifest)],check=True)
m=json.load(open(manifest))
c=m['sequences'][0]['canvases']
def f(i):
 n=c[i]['images'][0]['resource']['service']['@id'];a=B/f'{i:02d}.jpg'
 if not a.exists(): 
  r=subprocess.run(['curl','-fLsS','--retry','1','--max-time','20',n+'/full/180,/0/default.jpg','-o',str(a)],capture_output=True)
  if r.returncode: print(i,r.returncode,r.stderr.decode().splitlines()[-1])
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e:
 list(e.map(f,range(58)))
from PIL import Image,ImageDraw
for s in range(0,58,15):
 p=Image.new('RGB',(960,660),'white');d=ImageDraw.Draw(p)
 for j in range(15):
  i=s+j;path=B/f'{i:02d}.jpg';x=192*(j%5);y=218*(j//5)
  if path.exists():
   try:
    im=Image.open(path);im.thumbnail((185,198));p.paste(im,(x,y+20))
   except OSError: pass
  d.text((x+5,y+2),f'{i:02d} / {75654+i}',fill='black')
 p.save(D/f'atlas-{s//15}.jpg')

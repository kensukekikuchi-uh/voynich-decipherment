from pathlib import Path
from PIL import Image,ImageDraw
import json,subprocess,hashlib,sys
C=Path('/tmp/vm-units/plant')
def get(file,url):
 file=Path(file)
 if not file.exists():
  file.parent.mkdir(parents=True,exist_ok=True)
  subprocess.run(['curl','-fsSL','--max-time','120','--retry','1',url,'-o',str(file)],check=True)
 b=file.read_bytes()
 return b,dict(url=url,sha256=hashlib.sha256(b).hexdigest())
def metadata(face):
 url=f'https://simoneresearch.com/research/voynich/explorer/data/v1/folio/{face}.json'
 r,item=get(C/f's-{face}.json',url)
 return json.loads(r),item
def row(face,xyxy,sites):
 d,a=metadata(face)
 x0,y0,x1,y1=xyxy
 K=f'{face}-{x0}-{y0}-{x1}-{y1}'
 url=d['service']+f'/{x0},{y0},{x1-x0},{y1-y0}/full/0/default.jpg'
 raw,b=get(C/(K+'.jpg'),url)
 from io import BytesIO
 im=Image.open(BytesIO(raw)).convert('RGB')
 assert im.size==(x1-x0,y1-y0)
 p=im.copy()
 dr=ImageDraw.Draw(p)
 shifted={}
 for lid,lt,unk,box,*etc in d['lines']:
  if not box:continue
  x,y,z,w=box
  if x<x1 and y<y1 and z>x0 and w>y0:
   g=(x-x0,y-y0,z-x0,w-y0)
   if lid in sites: shifted[lid]=g
   dr.rectangle((g[0]-6,g[1]-5,g[2]+6,g[3]+5),fill='#9da7b2')
 for j in range(100,p.width,100):
  dr.line((j,0,j,p.height),fill='#81a8af')
  dr.text((j+2,4),str(j),fill='#282b33')
 for j in range(100,p.height,100):
  dr.line((0,j,p.width,j),fill='#81a8af')
  dr.text((4,j+1),str(j),fill='#282b33')
 p.save(C/(K+'-mask.png'))
 return dict(face=face,xyxy=xyxy,data=a,image=b,positions=shifted)
def first():
 return row('f88v',[255,0,2840,980],[f'f88v.{i}' for i in range(2,6)])
if __name__=='__main__':print(first())

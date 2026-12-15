from pathlib import Path
import math, json, sys
from PIL import Image,ImageDraw,ImageOps,ImageFilter
import numpy as np
P=Path(__file__).resolve().parent
out=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vgeom');out.mkdir(parents=True,exist_ok=True)
res=8
src=Image.open(P/'inputs/v70-inner.jpg').convert('RGB')
b=json.loads((P/'band_geometry.json').read_text())['approximate_boundary_theta_deg']
a=np.pi*(np.arange(-res*12,res*372)[None,:]/(res*180)-.5); rr=np.arange(230,330)[:,None]
x,y=692,722
X=np.round(x+rr*np.cos(a)).astype(int);Y=np.round(y+rr*np.sin(a)).astype(int)
col=Image.fromarray(np.asarray(src)[Y,X])
gray=col.convert('L')
background=gray.filter(ImageFilter.GaussianBlur(12))
fx=np.asarray(gray).astype(float); bg=np.asarray(background).astype(float)
enh=Image.fromarray(np.clip(200+2.0*(fx-bg),0,255).astype('uint8')).convert('RGB')
def cut(i,im):
 u=b[i];v=b[i+1] if i+1<len(b) else b[0]+360
 u,v=math.floor(res*(u+12-1.5)),math.ceil(res*(v+12+1.5))
 return im.crop((u,0,v,im.height)).resize((102,160))
for start in range(0,len(b),15):
 end=min(len(b),start+15); o=Image.new('RGB',(5*212,3*194),'white');d=ImageDraw.Draw(o)
 for i in range(start,end):
  j=i-start;x=212*(j%5);y=194*(j//5)
  d.text((x+10,y+4),f'{i+1:02d} ({b[i]:g} deg)',fill='black')
  o.paste(cut(i,col),(x+1,y+25));o.paste(cut(i,enh),(x+107,y+25));d.line((x+105,y+24,x+105,y+185),fill='#999999')
 o.save(out/f'tiles-{start//15}.png')

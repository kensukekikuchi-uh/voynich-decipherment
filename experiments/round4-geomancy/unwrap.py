from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
import sys, math
P=Path(__file__).resolve().parent
out=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vgeom')
out.mkdir(parents=True,exist_ok=True)
im=Image.open(P/'inputs'/'v70-inner.jpg').convert('RGB')
x,y=692,722
width=1440; Rmin,Rmax=215,345
a=np.pi*(np.arange(width)[None,:]/(width/2)-.5)
dr=np.arange(Rmin,Rmax+1)[:,None]
def go(base):
 d=np.asarray(base)
 X=np.round(x+dr*np.cos(a)).astype(int);Y=np.round(y+dr*np.sin(a)).astype(int)
 return Image.fromarray(d[Y,X])
for key,img in [('sharp',go(im)),('soft',go(im.filter(ImageFilter.GaussianBlur(2.5))))]:
 for j in range(2):
  r=img.crop((j*720,0,j*720+720,img.height));r=r.resize((1080,197))
  a=Image.new('RGB',(1080,223),'white');a.paste(r,(0,25));draw=ImageDraw.Draw(a)
  for z in range(0,720,20):
   xpos=int(z*1.5); draw.text((xpos+1,1),f'{(j*720+z)/4:g}',fill='black')
   draw.line((xpos,16,xpos,24),fill='black')
  a.save(out/f'band-{key}-{j}.png')

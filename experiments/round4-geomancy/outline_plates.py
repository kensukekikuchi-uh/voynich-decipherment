from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter,ImageOps
import numpy as np
import sys
P=Path(__file__).resolve().parent
D=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vgeom');D.mkdir(parents=True,exist_ok=True)
A=Image.open(P/'inputs'/'v70-inner.jpg').convert('RGB')
x,y=692,722
a=np.pi*(np.arange(1440)[None,:]/720-.5)
rr=np.arange(200,345)[:,None]
X=np.round(x+rr*np.cos(a)).astype(int);Y=np.round(y+rr*np.sin(a)).astype(int)
d=np.asarray(A)[Y,X]
for mode, m in [('raw',Image.fromarray(d)),('outline',ImageOps.autocontrast(Image.fromarray(d).filter(ImageFilter.MedianFilter(7)).convert('L'), cutoff=1).convert('RGB'))]:
 for k in range(6):
  p=m.crop((240*k,0,240*k+240,len(rr))).resize((720,290))
  o=Image.new('RGB',(740,316),'white');o.paste(p,(10,25))
  b=ImageDraw.Draw(o)
  for n in range(61):
   q=n*12+10
   b.line((q,17 if n%5==0 else 21,q,25),fill='black')
   if n%5==0: b.text((q+1,1),str(k*60+n),fill='black')
  o.save(D/f'units-{mode}-{k}.png')

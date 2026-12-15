from PIL import Image,ImageDraw
import numpy as np,sys
from pathlib import Path
D=Path(__file__).resolve().parent
out=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vspace');out.mkdir(parents=True,exist_ok=True)
im=np.asarray(Image.open(D/'inputs/ash370-25r.jpg').convert('RGB'))
x,y=607,943
n=2880
a=np.pi*(np.arange(n)[None,:]/(n/2)-.5)
r=np.arange(250,550)[:,None]
X=np.round(x+r*np.cos(a)).astype(int);Y=np.round(y+r*np.sin(a)).astype(int)
a=Image.fromarray(im[Y,X])
for i in range(4):
 z=a.crop((i*720,0,(i+1)*720,a.height));z=z.resize((900,300))
 plate=Image.new('RGB',(940,325),'white');plate.paste(z,(35,25))
 d=ImageDraw.Draw(plate)
 for u in range(0,900,50):
  d.text((u+36,1),str(i*90+u//10),fill='black');d.line((u+35,17,u+35,24),fill='black')
 for w in range(0,300,25):
  d.text((0,w+20),str(w+250),fill='black')
 plate.save(out/f'ash-polar-{i}.png')

cal=Image.open(out/'ash-polar-0.png').crop((230,126,550,213)).rotate(180).resize((640,174))
cal.save(out/'september.png')

"""Reconstruct local views. Clockwise; x=0 is 9 o'clock on each row."""
import json,os,hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw,ImageFont
from scipy.ndimage import map_coordinates
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
G=json.loads((H/'geometry.json').read_text())['data']
Y=H.parent/'calendar'/'yale'
S=json.loads((H/'yale.json').read_text())
out=D/'m13s'
out.mkdir(exist_ok=True)
for leaf,g in G.items():
 f=str(g['scan'])+'.jpg'
 src=(Y/f) if (Y/f).exists() else D/f
 assert hashlib.sha256(src.read_bytes()).hexdigest()==S[f]['sha256']
 im=Image.open(src).convert('RGB')
 x,y=g['center'];r0=g['rim']
 r1,r2=r0-45, r0+(335 if leaf=='f70v1' else 144)
 if leaf=='f70v2':r1-=98
 sub=im.crop((x-r2,y-r2,x+r2,y+r2))
 sub.save(out/(leaf+'-raw.png'))
 a=np.asarray(sub,dtype='f')
 w=round(2*np.pi*((r1+r2)/2))
 t=np.arange(w+175)/w*2*np.pi+np.pi
 r=np.arange(r2,r1,-1)[:,None]
 xy=np.stack([r*np.sin(t)+r2-.5,r*np.cos(t)+r2-.5])
 arr=np.stack([map_coordinates(a[:,:,c],xy,order=1,mode='nearest') for c in range(3)],axis=2).astype('uint8')
 strip=Image.new('RGB',(w+175,r2-r1+22),'white')
 strip.paste(Image.fromarray(arr),(0,22))
 d=ImageDraw.Draw(strip)
 for hr in range(13):
  x1=round(w*hr/12)
  d.text((x1,1),f'{(hr+8)%12+1}h/{x1}',fill='black',font=ImageFont.load_default(size=14))
  d.line((x1,12,x1,21),fill='red')
 strip.save(out/(leaf+'.png'))
 print(leaf,w,r1,r2)


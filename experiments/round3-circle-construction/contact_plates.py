"""Render the preselected radial sectors for manual review. Do not ship scan pixels."""
from geometry import BASE,CONFIG,im,polar
from PIL import Image,ImageDraw
from pathlib import Path
import numpy as np,sys
def run(dest):
    P=Path(dest);P.mkdir(exist_ok=True)
    z={
      'f57v':(730,903),
      'f67r2':(928,1207),
      'f68r3':(1070,1450),
      'Wellcome438_52':(140,253)}
    for f,(l,h) in z.items():
        d=CONFIG['figures'][f];a=im(d['file']);seed=d['seed']
        w=157;H=178
        p=Image.new('RGB',(4*w,2*H),'white')
        draw=ImageDraw.Draw(p)
        for k,ang in enumerate(range(0,360,45)):
            g,_=polar(a,seed,np.arange(l,h)[::-1],np.linspace(ang-8,ang+8,180))
            q=Image.fromarray(np.rint(g).astype('u1')).resize((w-4,H-19))
            x=k%4*w;y=k//4*H
            p.paste(q,(x,y+17));draw.text((x+2,y+2),str(ang)+' deg',fill='black')
            draw.line((x+w//2,y+8,x+w//2,y+17),fill='#3465AA')
        p.save(P/(f+'-contacts.jpg'),quality=96)
    return P
if __name__=='__main__':print(run(sys.argv[1] if len(sys.argv)>1 else '/tmp/voynich_circle_contacts'))

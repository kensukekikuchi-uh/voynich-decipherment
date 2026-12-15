"""Reproduce only the local image used for blinding, not redistributed."""
import hashlib,os,random,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
C={
    '5b':(1508,334),'8':(2147,205),'15':(871,985),'19':(2280,904),'20':(2462,883),'21opar':(1155,1435),
    '13qokor':(1443,893),'21doror1':(722,1436),'21doror2':(770,1433),'21okor':(1318,1433),'21otoraiin':(1748,1431),
    '17':(1373,985)}
order=list(C)
random.Random(5948).shuffle(order)
if __name__=='__main__':
 p=Path(os.environ['VOY_MARG_DATA'])/'1006247.jpg'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='111f6dfc34b8ecb9230cb5a0d144afef4cbd788048ddda2f440108941c91d5e5'
 im=Image.open(p)
 plate=Image.new('RGB',(315*4,229*3),'white')
 d=ImageDraw.Draw(plate)
 for j,k in enumerate(order):
    x=j%4*315+46;y=j//4*229+11
    u,v=C[k];tile=im.crop((u-32,v-25,u+32,v+25)).resize((256,200),Image.Resampling.LANCZOS)
    plate.paste(tile,(x,y))
    d.text((x-45,y+78),f'{j+1:02}',font=ImageFont.truetype('DejaVuSans.ttf',26),fill='darkblue')
    for q in [y-9,y+167]:d.line((x+128,q,x+128,q+40),fill='red',width=3)
 plate.save(sys.argv[1])
 print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest());print(*order)

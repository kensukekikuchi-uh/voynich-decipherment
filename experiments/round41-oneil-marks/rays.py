"""Native images to check visibility of the eight rays. No mark corrections."""
from pathlib import Path
import math,hashlib,os
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
src=Path(os.environ.get('F57_IMAGE','/tmp/vm-units/sign/f57v.jpg'))
assert hashlib.sha256(src.read_bytes()).hexdigest()=='2bf46dbeaaaab4a97075f46f503582da0eef2b352eb92277d7a3b6db1a3a0b8c'
im=Image.open(src).convert('RGB')
sheet=Image.new('RGB',(2*408,4*266),'white')
d=ImageDraw.Draw(sheet)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
for i in range(8):
    a=i*math.pi/4
    x=round(1741+1120*math.sin(a));y=round(1443-1120*math.cos(a))
    # crop around track at 1:1 before rotation. Pillow affine inverse.
    c=192;v=110
    s=im.transform((2*c,2*v),Image.Transform.AFFINE,
      (math.cos(a),-math.sin(a),x-c*math.cos(a)+v*math.sin(a),
       math.sin(a), math.cos(a),y-c*math.sin(a)-v*math.cos(a)),
       Image.Resampling.NEAREST)
    X=408*(i%2);Y=266*(i//2)
    d.text((X+8,Y+2),'%d°    x=%d, y=%d'%(i*45,x,y),fill='#304775',font=font)
    sheet.paste(s,(X+8,Y+33))
    for dt in (-5,-2,0,2,5):
        px=X+8+c+round(math.tan(math.radians(dt))*1120)
        for y0 in [Y+22,Y+253]:
            d.line((px,y0,px,y0+10),fill={5:'#7d7e81',2:'#0006bd',0:'#bd0030'}[abs(dt)],width=2)
    print(i*45,x,y,'https://collections.library.yale.edu/iiif/2/1006187/%d,%d,310,310/full/0/default.jpg'%(x-155,y-155))
sheet.save(P/'NATIVE.jpg',quality=93,subsampling=0)

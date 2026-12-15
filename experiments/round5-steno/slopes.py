from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import hashlib
f=Path('tavola1.png')
assert hashlib.sha256(f.read_bytes()).hexdigest()=='eedd600fa4ede53729e65323c66d5cdd03aee1f9b3ef63377526c4a51615b31a'
f=Image.open(f).convert('RGB')
for i,y0 in enumerate([245,314,387,456,548,626,725],1):
 for j,(x0,x1)in enumerate([(0,1000),(900,1900),(1800,2800)],1):
  a=[326,411,465,551,635,710,800][i-1]
  q=f.transform((1000,102),Image.Transform.AFFINE,(1,0,x0,(a-y0)/2800,1,y0+x0*(a-y0)/2800-46))
  cp=Image.new('RGB',(1000,102+44),'white');cp.paste(q,(0,22))
  d=ImageDraw.Draw(cp)
  for x in range(50,993,50):
   for y in (0,22+102):
    d.line((x,y,x,y+21),fill='#234ade')
    d.text((x+2,y+2),str(x0+x),fill='#324da4',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13))
  cp.resize((1500,219)).save('S%d-%d.png'%(i,j))


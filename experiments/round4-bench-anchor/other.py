from rows import row,metadata,C
from PIL import Image
from pathlib import Path
from io import BytesIO
import json
def second():
 sites=[f'f99r.{i}' for i in range(20,28)]
 # im data from same region. Off-image .22 box fills location gap: blind thumbnail before manual mark.
 d=row('f99r',[135,1050,2535,1700],sites)
 im=Image.open(C/'f99r-135-1050-2535-1700-mask.png')
 im.resize((600,163),Image.Resampling.BOX).save(C/'second-mask-small.png')
 orig=Image.open(C/'f99r-135-1050-2535-1700.jpg')
 orig.crop((750,0,1130,175)).resize((38,18),Image.Resampling.BOX).resize((380,180),Image.Resampling.NEAREST).save(C/'second-gap.png')

 # Estimate envelope from low-resolution spacing only; .22 lies below a previous line in the missing-geometry slot.
 blind=im.copy()
 from PIL import ImageDraw
 dr=ImageDraw.Draw(blind)
 dr.rectangle((808,62,1060,128),fill='#9da7b2')
 small=orig.resize((240,65),Image.Resampling.BOX).resize(orig.size,Image.Resampling.NEAREST)
 for u in [blind,small]:
  s=u.copy()
  dr=ImageDraw.Draw(s)
  for x in range(100,s.width,100):
   dr.line((x,0,x,s.height),fill='#81a8af');dr.text((x+3,12),str(x),fill='black')
  for y in range(100,s.height,100):dr.line((0,y,s.width,y),fill='#81a8af')
  s=s.crop((0,0,s.width,475)).resize((1800,356))
  s.save(C/('second-full.png' if u is small else 'second-opaque.png'))
 return d
if __name__=='__main__':print(second())

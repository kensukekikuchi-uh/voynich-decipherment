"""Blind visual comparison as registered. Indices deliberately do not indicate target roles."""
from crib import *
from PIL import Image,ImageDraw
import random
def chart():
 out=Image.new('RGB',(900,440),'#efefef')
 draw=ImageDraw.Draw(out);rows=[]
 R=random.Random(8261514)
 for k,(src,points,(w,h))in enumerate([
 ('m22ia0-327.jpg',[(2898,2385,'grece:r'),(2819,2007,'ex:x'),(2952,2007,'extrinsecis:x'),(3016,2385,'target3:r'),(3055,2385,'target5:?')],(62,60)),
 ('m22ia1-483.jpg',[(771,426,'grece:r'),(871,696,'simplex:x'),(1615,400,'ex:x'),(848,426,'target3:r'),(874,426,'target5:?')],(28,28))]):
  im=Image.open(source(src)).convert('RGB')
  R.shuffle(points)
  for i,(x,y,label) in enumerate(points):
   tile=im.crop((x-w//2,y-h//2,x+w//2,y+h//2))
   q=len(rows)+1;u=i*180+90;v=k*220
   out.paste(tile.resize((170,170),Image.Resampling.LANCZOS),(u-85,v+24))
   draw.text((u-75,v+4),str(q).zfill(2),fill='black')
   for j in [v+8,v+194]:draw.rectangle((u-2,j,u+2,j+15),fill='#b82323')
   rows.append([q,src,x,y,w,h,label])
 return out,rows
if __name__=='__main__':
 lock()
 out,rows=chart();save('chart.json',rows)
 out.save(D/'m22type.png');print(sha((D/'m22type.png').read_bytes()))

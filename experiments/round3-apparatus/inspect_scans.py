from cat import *
from PIL import Image,ImageDraw,ImageFont
from plates import candidates
def sheets(prefix,width,height,count):
 rows=[t for t in candidates() if t[0].startswith(prefix)]
 for j in range(0,len(rows),count):
  w,h=width,height
  out=Image.new("RGB",(2*w,(count//2)*h),'#f5f4f0');p=ImageDraw.Draw(out)
  for n,(f,_,_,id,_) in enumerate(rows[j:j+count]):
   if not (C/f).is_file() or (C/f).read_bytes()[-2:]!=bytes([255,217]):continue
   im=Image.open(C/f);im.thumbnail((w-4,h-25))
   x,y=n%2*w,n//2*h
   p.text((x+1,y+2),f+' '+id,fill='black',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',15))
   out.paste(im,(x+(w-im.width)//2,y+22))
  out.save(C/(prefix+str(j)+'_set.jpg'),quality=92)
if __name__=='__main__':
 sheets('M',510,650,4);sheets('V',680,660,4)

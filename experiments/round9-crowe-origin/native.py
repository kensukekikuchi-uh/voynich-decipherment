import math, json, random, hashlib, os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
def make():
 raw=Image.open('1006205.jpg');raw.load()
 m=Image.open('1006200.jpg')
 m.crop((1384,1166,2584,2366)).save('anonymous-lines.png')
 positions=json.load(open('boxes.json'))
 items=list(range(23,33));random.Random(621907).shuffle(items)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',19)
 out=Image.new('RGB',(920,5*230),'white')
 draw=ImageDraw.Draw(out)
 for i,n in enumerate(items):
  x0,y0,x1,y1=positions[str(n)]
  x,y=round((x0+x1)/2),round((y0+y1)/2)
  a=math.degrees(math.atan2(y-1694,x-1627))+90
  img=raw.crop((x-220,y-220,x+220,y+220)).rotate(a,Image.Resampling.BICUBIC)
  img=img.crop((75,155,365,285))
  img=ImageOps.autocontrast(img.convert('L'),cutoff=(.4,.4)).resize((435,195),Image.Resampling.LANCZOS)
  left=460*(i%2)+10
  top=230*(i//2)
  out.paste(img,(left,top+28))
  draw.text((left,top+2),f'{i+1:02}',fill='black',font=font)
 out.save('native.png')
 open('native-order.json','w').write(json.dumps(items)+'\n')
 print(hashlib.sha256(open('native.png','rb').read()).hexdigest())
if __name__=='__main__':make()

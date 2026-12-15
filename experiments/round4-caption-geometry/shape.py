from acquire import cache,plates,roman
import numpy as np
from PIL import Image,ImageDraw,ImageFont
def prepare(n):
 p=Image.open(cache/('nap'+roman(n)+'.jpg')).convert('RGB')
 h=p.height//6; w=p.width//8
 d=np.asarray(p,dtype=np.float32)[:h*6,:w*8].reshape(h,6,w,8,3)
 # Visualization for scientific scoring only. 48-pixel cells obliterate small lettering.
 m=d.mean((1,3))
 r,g,b=d.transpose(4,0,1,2,3)
 red=(r-g>40)&(r-b>40)&(r>90)
 dark=(r+g+b<355)
 p_red=red.mean((1,3))
 p_dark=dark.mean((1,3))
 base=(m*.6 + (1-p_dark[...,None])*.4*255)
 emph=(p_red>.072)
 base[emph]=[190,52,29]
 z=Image.fromarray(base.astype(np.uint8)).resize((8*w,6*h),Image.Resampling.NEAREST)
 dr=ImageDraw.Draw(z);font=ImageFont.truetype('DejaVuSans-Bold.ttf',13)
 for x in range(100,z.width,100):
  dr.line((x,0,x,z.height),fill='#6a909e')
  if x%200==0: dr.text((x+2,20),str(x),font=font,fill='#1b3652')
 for y in range(100,z.height,100):
  dr.line((0,y,z.width,y),fill='#6a909e')
  if y%200==0:dr.text((30,y+1),str(y),font=font,fill='#1b3652')
 dr.rectangle((0,0,40,22),fill='#ddd')
 dr.text((2,2),str(n),font=font,fill='#1b3652')
 return z
if __name__=='__main__':
 for n in plates:prepare(n).save(cache/f'n-shape{n}.png')

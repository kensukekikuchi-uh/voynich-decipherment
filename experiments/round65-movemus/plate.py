from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import hashlib,io,base64,sys,random
from functools import lru_cache
import os
D=Path(os.environ.get('VOY_MARG_DATA','inputs'))
A=D/'1006146.jpg'
B=D/'1006226.jpg'
C=D/'1006104.jpg'
cas=[('a5',A,1254,609),('a8',A,1736,597),('a11',A,797,699),('a34',A,1240,1008),('b3',B,737,433),('b7',B,1297,453),('b9',B,1684,456),('b10',B,1914,454),('c12',C,721,600),
('a3',A,848,621),('a12',A,1061,702),('a14',A,1510,694),('a32',A,797,1011),('bP3',B,621,898),('bP4',B,774,899)]
random.Random(641265).shuffle(cas)
@lru_cache(None)
def pic(n):return Image.open(n)
im=Image.new('RGB',(3*421,5*237),'white')
r=ImageDraw.Draw(im)
ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
for i,(label,fn,x,y) in enumerate(cas):
 u=i%3*421;v=i//3*237
 rect=(x-22,y-85,x+163,y+24); b=pic(fn).crop(rect)
 im.paste(b.resize((370,218),Image.Resampling.LANCZOS),(u+40,v+9));r.text((u+4,v+169),f'{i+1:02}',fill='black',font=ft)
 print(i+1,label,fn.name,x,y,rect)
f=io.BytesIO();im.save(f,'PNG');print(hashlib.sha256(f.getvalue()).hexdigest())


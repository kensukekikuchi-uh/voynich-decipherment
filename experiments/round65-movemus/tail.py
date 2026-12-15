from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import os,hashlib,io,base64,sys,random
D=Path(os.environ.get("VOY_MARG_DATA","inputs"));p=D/'1006104.jpg'
z=Image.open(p)
items=[("A",785,600),("2.3l",956,606),("7.2l",647,985),("7.doal",1389,1011),("8.otol",1348,1078),("11.qokol",793,1301),("1.pocheody",551,512),("1.qopchey",852,521),("2.oe..s",2070,592),("3.sheal",642,677),("6.de..od",1104,932),("13.shey",967,1469)]
random.Random(65271).shuffle(items)
im=Image.new('RGB',(4*225,3*256),'white')
r=ImageDraw.Draw(im)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
for j,(label,x,y) in enumerate(items):
 u=j%4*225;v=j//4*256
 raw=(x-35,y-29,x+35,y+46)
 b=z.crop(raw).resize((210,225),Image.Resampling.LANCZOS)
 im.paste(b,(u+8,v+17));r.text((u+3,v-4),f'{j+1:02}',fill='black',font=font)
 for a in [v+5,v+243]:r.line([(u+113,a),(u+113,a+10)],fill='red',width=3)
 if '--map' in sys.argv:print(j+1,label,raw)
o=io.BytesIO();im.save(o,'PNG')
print(hashlib.sha256(o.getvalue()).hexdigest())

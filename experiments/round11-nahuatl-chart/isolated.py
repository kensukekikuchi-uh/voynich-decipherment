"""Masked, same image observations. No decision on semantics."""
from fetch import *
from PIL import Image,ImageDraw
import random
r=Image.open(C/'jt-100v.jpg')
locs=[('1-o',597,106),('5-o',304,656),('6-y',720,662),('6-o',837,657),('6-last',942,650),('7-y',1219,679),('7-last',1375,672),('8-last',1800,658),('9-a',2141,622)]
random.Random(19157).shuffle(locs)
out=Image.new('RGB',(3*230,3*258),'white');draw=ImageDraw.Draw(out)
for i,(name,x,y) in enumerate(locs):
 a=i%3*230;b=i//3*258
 draw.text((a+10,b+3),'%02d'%(i+1),fill='black')
 out.paste(r.crop((x-36,y-37,x+36,y+41)).resize((216,234),Image.Resampling.BICUBIC),(a+6,b+19));draw.line((a+113,b+9,a+113,b+18),fill='red',width=2);draw.line((a+113,b+253,a+113,b+257),fill='red',width=2)
p=C/'jtiso.png';out.save(p);print(sha(p));print(locs)

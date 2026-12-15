from PIL import Image,ImageDraw,ImageFont
import json,hashlib,random
from pathlib import Path
import os,sys
D=Path(os.environ['VOY_MARG_DATA'])
boxes={"f8r.14":["1006090.jpg",295,2202,660,2437],"f30v.1":["m56-1006133.jpg",663,409,1020,659],"f35r.1":["m19imgs/f35r.jpg",423,336,1030,686],"f80r.34":["1006218.jpg",248,1864,551,2008],"f86v6.13":["1006229.jpg",5465,1130,5738,1232],"f95v1.1":["1006243.jpg",533,366,936,550],"f99v.37":["1006247.jpg",633,2422,1068,2625],"f100r.12":["1006248.jpg",1202,1256,1448,1416],"f100v.14":["m56-1006249.jpg",421,1231,609,1356],"f102r2.16":["1006251.jpg",5500,2030,5980,2260],"f8v.1":["1006091.jpg",443,295,896,582],"s1":["1006090.jpg",298,1803,720,1959],"s2":["1006218.jpg",270,2007,595,2160],"s3":["1006229.jpg",5447,1009,5790,1130]}
items=list(boxes)
random.Random(560).shuffle(items)
plate=Image.new('RGB',(1020,1470),'white')
draw=ImageDraw.Draw(plate)
for i,k in enumerate(items):
 f,*b=boxes[k]
 crop=Image.open(D/f).crop(b)
 scale=min(460/crop.width,195/crop.height)
 im=crop.resize((round(scale*crop.width),round(scale*crop.height)))
 x=i%2*510
 y=i//2*210
 plate.paste(im,(x+47+(460-im.width)//2,y+(210-im.height)//2))
 draw.text((x+5,y+83),f'{i+1:02}',font=ImageFont.truetype('DejaVuSans.ttf',23),fill='black')
plate.save(sys.argv[1])
print(items,hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())

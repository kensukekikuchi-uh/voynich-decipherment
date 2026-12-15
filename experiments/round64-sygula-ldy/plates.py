#!/usr/bin/env python3
"""Regenerate the masked three crop plate from frozen Yale sample inputs."""
import sys
from pathlib import Path
from PIL import Image,ImageDraw
p=Path(sys.argv[1]); out=Path(sys.argv[2]);
spec=[('A','y13r.jpg',(423,1090,590,1185)),('B','y22r.jpg',(1090,1826,1303,1952)),('C','y99v.jpg',(454,1247,645,1353))]
w=740;h=315
x=Image.new('RGB',(w,len(spec)*h),(255,255,255))
for i,(lab, name, box) in enumerate(spec):
    im=Image.open(p/name).convert('RGB').crop(box)
    im=im.resize((im.width*2,im.height*2),Image.Resampling.BICUBIC)
    off_y=i*h+40
    x.paste(im, (110,off_y))
    ImageDraw.Draw(x).text((65,off_y+im.height//2),lab,fill=(0,0,0))
x.save(out,optimize=False,compress_level=6)

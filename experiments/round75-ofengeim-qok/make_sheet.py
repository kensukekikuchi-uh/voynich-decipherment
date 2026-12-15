#!/usr/bin/env python3
from PIL import Image, ImageDraw
from pathlib import Path
import hashlib
import random
import sys

src=Path(sys.argv[1])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='6fd33917722a97ef0c93f905885963332645c1a1c81f60f03a165b12007a7fc3'
im=Image.open(src)
rows=[('6L',(375,625,883,697),(673,673)),('6R',(1450,671,2520,747),(728,716)),
      ('7L',(375,684,883,761),(740,737)),('7R',(1450,728,2520,803),(780,778)),
      ('8L',(375,756,883,822),(801,794)),('8R',(1450,791,2520,865),(835,832))]
random.Random(1845).shuffle(rows)
a=Image.new('RGB',(1260,6*105),'white')
d=ImageDraw.Draw(a)
for i,(k,b,y) in enumerate(rows,1):
    top=(i-1)*105
    a.paste(im.crop(b),(72,top+12))
    d.text((26,top+40),f"{i:02}",fill='black')
    for x,Y in ((72,y[0]),(72+b[2]-b[0],y[1])):
        dy=top+12+Y-b[1]
        if x==72: d.line((x-11,dy,x-2,dy),fill='#a82012',width=2)
        else: d.line((x+1,dy,x+11,dy),fill='#a82012',width=2)
a.save(sys.argv[2])

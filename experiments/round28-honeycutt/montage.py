"""R28 gap ROI montage from a single Yale original. Does not write to the original."""
from PIL import Image, ImageDraw,ImageFont
from pathlib import Path
import random, hashlib,sys
f=Path(sys.argv[1]);assert hashlib.sha256(f.read_bytes()).hexdigest()=='2897cf3214d13176c9d708a9f4f9030752a50922271ade7286c0c2cd73b811fd'
# x, y, IVTFF reading; y is the approximate baseline-minus-15.
cuts=[(1626,928,10,'l,c'),(1454,2073,28,'s,a'),(622,2731,38,'s,y'),(1428,2905,41,'l,s'),(1466,2905,41,'s,a'),
      (1548,692,6,'l.d'),(1953,1710,23,'l.c'),(1945,1380,17,'y.s'),(2010,1380,17,'s.o'),(2134,530,3,'y.s'),
      (1511,692,6,'al'),(1906,1710,23,'al'),(2021,530,3,'ho'),(1674,1380,17,'al'),(1496,2905,41,'al')]
random.Random(5817).shuffle(cuts)
im=Image.open(f);out=Image.new('RGB',(3*470,5*189),'#f7f7f7')
dr=ImageDraw.Draw(out);font=ImageFont.truetype('DejaVuSans.ttf',17)
for i,(x,y,ln,gap)in enumerate(cuts):
    l=(i%3)*470+37;t=(i//3)*189+12
    out.paste(im.crop((x-102,y-46,x+102,y+32)).resize((408,156),Image.Resampling.LANCZOS),(l,t))
    dr.text((l-29,t+64),f'{i+1:02}',font=font,fill='black')
    for y1,y2 in [(t-6,t+12),(t+147,t+164)]:dr.line((l+204,y1,l+204,y2),fill='#d7081d',width=3)
    print(i+1,ln,x,y,gap)
out.save(sys.argv[2])


"""Rebuild randomized glyph-only board as temporary image for visual check.
Do not package scans. Python 3.12 / Pillow.
"""
from pathlib import Path
import json, os, random,sys,hashlib
from PIL import Image,ImageDraw,ImageFont
root=Path(os.environ.get('VOY_MARG_DATA','inputs'))
src=json.loads(Path('sources.json').read_text())
def image(key):
    f=root/key
    assert hashlib.sha256(f.read_bytes()).hexdigest()==src[key]['sha256']
    return Image.open(f)
images={'A':image('1006224.jpg'),'B':image('1006209.jpg'),'C':image('m38f37r.jpg')}
# picked as visible-contrast and local ambiguity checks only, not random frequency samples
keys=[
 ('A',715,2371,'target left'),('A',778,2377,'target right'),
 ('B',970,2688,'target left'),('B',1023,2688,'target right'),
 ('C',1840,1318,'target left'),('C',1908,1320,'target right'),
 ('A',508,2348,'l dal'),('A',662,2362,'l cheol'),
 ('A',562,2597,'s initial'),('A',694,2729,'r darolsy'),('A',773,2732,'s darolsy'),
 ('B',1224,2640,'l qolsheol final'),('B',1192,2691,'l olol'),
 ('C',1748,1248,'r shor'),('C',1913,1234,'r sheor'),('C',2035,1219,'r dar')]
random.Random(395277).shuffle(keys)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
plate=Image.new('RGB',(1104,1440),'#f5f6f9')
d=ImageDraw.Draw(plate)
for i,(f,x,y,nom) in enumerate(keys):
    a=276*(i%4); b=360*(i//4)
    d.text((a+12,b+3),f'{i+1:02}','black',font=font)
    d.line((a+137,b+4,a+137,b+23),'red',3)
    d.line((a+137,b+336,a+137,b+354),'red',3)
    plate.paste(images[f].crop((x-31,y-38,x+31,y+38)).resize((248,304),Image.Resampling.LANCZOS),(a+13,b+27))
plate.save(sys.argv[1]);print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
for i,k in enumerate(keys):print(i+1,*k)


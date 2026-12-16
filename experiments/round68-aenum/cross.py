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
images={'F':image('1006218.jpg'),'G':image('m35f116r.jpg')}
keys=[
    ('F',314,1248,'24.1'),('F',366,1249,'24.3'),
    ('F',315,1396,'27.1'),('F',364,1391,'27.3'),
    ('F',385,2955,'50.1'),('F',451,2950,'50.3'),
    ('F',402,3132,'53.1'),('F',473,3130,'53.3'),
    ('G',906,1144,'17.5.1'),
    ('F',316,1297,'d dar'),('F',478,1340,'d dar'),('F',1084,3000,'d daiin'),
    ('G',271,1153,'d dain'),('G',269,1097,'d dar'),('G',1040,1083,'d lchedy'),
    ('F',482,1195,'l isolated'),('F',317,1346,'l lchol'),('F',649,3003,'l ol'),
    ('G',923,1093,'l lchedy'),('G',876,1096,'l ol')]
random.Random(47119).shuffle(keys)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',17)
plate=Image.new('RGB',(1104,1800),'#f5f6f9')
d=ImageDraw.Draw(plate)
for i,(f,x,y,nom) in enumerate(keys):
    a=276*(i%4); b=360*(i//4)
    d.text((a+12,b+3),f'{i+1:02}','black',font=font)
    d.line((a+137,b+4,a+137,b+23),'red',3)
    d.line((a+137,b+336,a+137,b+354),'red',3)
    plate.paste(images[f].crop((x-31,y-38,x+31,y+38)).resize((248,304),Image.Resampling.LANCZOS),(a+13,b+27))
plate.save(sys.argv[1]);print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
for i,k in enumerate(keys):print(i+1,*k)


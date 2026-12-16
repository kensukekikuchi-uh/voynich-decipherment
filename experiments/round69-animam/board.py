"""Regenerate the unpublished measurement panel from institutional JPEGs; do not package images."""
import sys,os,hashlib,random
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
base=Path(os.environ.get('VOY_MARG_DATA','inputs'))
imgs={'A':Image.open(base/'1006146.jpg'),'B':Image.open(base/'1006104.jpg')}
cells=[
 ('A',1427,1296,'target 37r.8 otal'),
 ('B',1317,1074,'target 16r.8 otol'),
 ('A',925,611,'o 37r.1 qotor'),
 ('A',872,700,'a 37r.2 okaiin'),
 ('A',1579,686,'a 37r.2 qokaiin'),
 ('A',896,1178,'o 37r.7 qokor'),
 ('A',675,1182,'o 37r.7 kor'),
 ('B',1036,533,'a 16r.1 sykaiin'),
 ('B',920,610,'o 16r.2 kol'),
 ('B',1356,615,'o 16r.2 otody'),
 ('B',701,1138,'a 16r.9 ytaiin'),
 ('B',468,1218,'o 16r.10 toror')]
random.Random(3616996).shuffle(cells)
board=Image.new('RGB',(4*264,3*214),'#f8f8fd')
d=ImageDraw.Draw(board);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
for i,(k,x,y,lab) in enumerate(cells,1):
    u=(i-1)%4*264;v=(i-1)//4*214
    seg=imgs[k].crop((x-28,y-20,x+28,y+20))
    board.paste(seg.resize((224,160),Image.Resampling.LANCZOS),(u+20,v+27))
    d.text((u+12,v+3),'%02d'%i,'black',font=font)
    for low in [3,190]:d.line((u+132,v+low,u+132,v+low+20),'#d00',2)
    print(i,k,x,y,lab)
board.save(sys.argv[1]);print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())

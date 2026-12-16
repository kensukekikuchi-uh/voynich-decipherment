"""Create the unpublished local p comparison; pixel coordinates are not transcriptions."""
import os,sys,hashlib,random
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
im=Image.open(Path(os.environ.get("VOY_MARG_DATA","inputs"))/"m69v4961_116.jpg")
cells=[(1663,508,'target'),(734,450,'per mundum'),(470,536,'perlatum'),(692,531,'per Dalmatias'),(877,1969,'permoueri'),(783,2014,'percepta'),(393,491,'pro'),(823,772,'proximo'),(831,816,'probarentur'),(633,2056,'propriae'),(792,2101,'protinus'),(682,635,'Pelagianae')]
random.Random(695414).shuffle(cells)
panel=Image.new('RGB',(208*4,235*3),'#f3f7fa')
d=ImageDraw.Draw(panel)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
for i,(x,y,role) in enumerate(cells,1):
    u=(i-1)%4*208;v=(i-1)//4*235
    seg=im.crop((x-19,y-19,x+19,y+19))
    panel.paste(seg.resize((190,190),Image.Resampling.LANCZOS),(u+9,v+30))
    d.text((u+8,v+4),'%02d'%i,'#13133b',font=font)
    print(i,x,y,role)
panel.save(sys.argv[1])
print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())

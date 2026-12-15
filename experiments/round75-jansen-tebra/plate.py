import csv
from pathlib import Path
import sys
from PIL import Image, ImageDraw

src,dst=map(Path,sys.argv[1:3])
p=Path(__file__).with_name("Y-CROPS.tsv")
rows=list(csv.DictReader(p.read_text().splitlines(),delimiter='\t'))
im=Image.new('RGB',(900,629),'white')
draw=ImageDraw.Draw(im)
for j,r in enumerate(rows):
    k=r['id']
    tile=Image.open(src/r['cache']).convert('RGB').crop(tuple(int(r[c]) for c in ('x1','y1','x2','y2')))
    tile=tile.resize((2*tile.width,2*tile.height),Image.Resampling.BICUBIC)
    x=12+450*(j%2);y=28+206*(j//2)
    im.paste(tile,(x,y))
    draw.text((x,y-17),k,fill='black')
im.save(dst)

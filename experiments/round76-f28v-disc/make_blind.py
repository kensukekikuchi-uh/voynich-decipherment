from pathlib import Path
from PIL import Image, ImageDraw, ImageOps, ImageFont
import random,hashlib,csv
HERE=Path(__file__).resolve().parent
RAW=HERE/'inputs'
rows=list(csv.DictReader((HERE/'GEOMETRY.tsv').open(), delimiter='\t'))
random.Random(284957).shuffle(rows)
font=ImageFont.load_default(size=14)
def panel(r):
    f=r['source']; b=tuple(int(r[l])for l in ('x0','y0','x1','y1'))
    crop=ImageOps.grayscale(Image.open(RAW/(f+'.jpg')).crop(b)).convert('RGB')
    z=Image.new('RGB',(428,354),'white'); z.paste(crop.resize((416,320),Image.Resampling.LANCZOS),(6,20))
    fx0,fy0,fx1,fy1=(int(r[l]) for l in ('focus_x0','focus_y0','focus_x1','focus_y1'))
    X1=6+2*(fx0-b[0]);Y1=20+2*(fy0-b[1]);X2=6+2*(fx1-b[0]);Y2=20+2*(fy1-b[1])
    draw=ImageDraw.Draw(z)
    for i,x,y in [(0,X1,Y1),(1,X2,Y1),(2,X1,Y2),(3,X2,Y2)]:
        dx=10 if not i%2 else -10;dy=8 if i<2 else -8
        draw.line((x+dx,y,x,y,x,y+dy),fill=(45,129,175),width=2)
    return z
for n in (1,2):
    batch=rows[(n-1)*8:n*8]; o=Image.new('RGB',(4*428,2*354),'white')
    for j,r in enumerate(batch):
        z=panel(r);ImageDraw.Draw(z).text((5,0),f'{(n-1)*8+j+1:02d}',fill='black',font=font)
        o.paste(z,((j%4)*428,(j//4)*354))
    o.save(HERE/f'neutral{n}.png')
    print(n,hashlib.sha256((HERE/f'neutral{n}.png').read_bytes()).hexdigest())
(HERE/'BLIND-MAP.tsv').write_text('slot\tid\n'+''.join(f'{i:02d}\t{r["id"]}\n'for i,r in enumerate(rows,1)))


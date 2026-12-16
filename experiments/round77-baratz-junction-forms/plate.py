#!/usr/bin/env python3
"""Make semi-blind pair panels from locked public images, no text overlays."""
import argparse,csv
from hashlib import sha256
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser()
p.add_argument('coord',type=Path);p.add_argument('mapping',type=Path);p.add_argument('out',type=Path)
p.add_argument('--image-dir',type=Path,required=True,help="Directory with {image_key}.jpg")
a=p.parse_args()
with a.coord.open() as f: rr=list(csv.DictReader(f,delimiter='\t'))
# SHA ranking fixes the order without referring to results.
rr.sort(key=lambda z:sha256(('24b7d1:'+z['name']).encode()).hexdigest())
folder={}
ims=[]
for x in rr:
    fname=a.image_dir/(x['image_key']+'.jpg')
    if not fname.exists():raise FileNotFoundError(fname)
    if fname not in folder:folder[fname]=sha256(fname.read_bytes()).hexdigest()
    assert folder[fname]==x['sha256'],str(fname)
    if not int(x['mark_x']):continue
    im=Image.open(fname).convert('RGB')
    box=tuple(int(x[j]) for j in ('x0','y0','x1','y1'))
    ims.append((x,im.crop(box)))
a.out.mkdir(exist_ok=True,parents=True)
for n in range(0,len(ims),5):
    panel=Image.new('RGB',(700,5*196),'white'); z=ImageDraw.Draw(panel); font=ImageFont.load_default(size=20)
    for j,(x,im) in enumerate(ims[n:n+5]):
        y=36+196*j; start=62
        panel.paste(im,(start,y))
        xx=int(x['mark_x'])-int(x['x0'])+start
        z.text((8,y+im.height//2),f'{n+j+1:02d}',fill='#222222',font=font)
        for yy in (y-10,y+im.height+1):
            z.line((xx,yy,xx,yy+8),fill='#ae1022',width=3)
        # Put a quiet horizontal scale of 25 original pixels in plate margin.
        z.line((start,y+im.height+20,start+25,y+im.height+20),fill='#555555',width=3)
    panel.save(a.out/f'anon-{n//5+1}.png')
with a.mapping.open('w',newline='') as f:
    w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(['anonymous','name','site','mark_original_x'])
    for i,(x,im) in enumerate(ims,1):w.writerow([f'{i:02d}',x['name'],x['locus'],x['mark_x']])

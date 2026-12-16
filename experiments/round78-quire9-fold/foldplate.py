"""Extract geometrically registered manuscript strips; input images are not redistributed."""
import argparse, csv, hashlib, math, random
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
p=argparse.ArgumentParser()
p.add_argument('--input',default='inputs')
p.add_argument('--folds',default='FOLDS.tsv')
p.add_argument('--out',default='plates')
args=p.parse_args()
indir,od=Path(args.input),Path(args.out);od.mkdir(exist_ok=True)
folds={t['name']:t for t in csv.DictReader(open(args.folds),delimiter='\t')}
ims={}
for r in folds.values():
    im=r['photo']
    if im not in ims:
        ims[im]=np.asarray(Image.open(indir/(im+'.jpg')).convert('RGB'))
def scan(name,span=None):
    r=folds[name];im=ims[r['photo']]
    y0,y1,x0,x1,x2,x3,x4=[int(r[k]) for k in ['y0','y1','x_0','x_25','x_50','x_75','x_100']]
    h=y1-y0+1
    ys=np.arange(y0,y1+1)
    xs=np.rint(np.interp(ys,np.linspace(y0,y1,5),[x0,x1,x2,x3,x4])).astype(int)
    span=round(.035*h) if span is None else span
    coord=xs[:,None]+np.arange(-span,span+1)[None,:]
    col=im[ys[:,None],np.clip(coord,0,im.shape[1]-1)].copy()
    col[(coord<0)|(coord>=im.shape[1])]=[216,223,232]
    return Image.fromarray(col),y0,y1

random_ids=list(folds)
random.Random(7819201).shuffle(random_ids)
ids={name:f'{i:02d}' for i,name in enumerate(random_ids,1)}
with open(od/'key.tsv','w') as O:
    O.write('id\tsequence\tclass\n')
    for z in sorted(folds,key=ids.get):
        print(ids[z],z,folds[z]['type'],sep='\t',file=O)

for name in sorted(folds,key=ids.get):
    I,y0,y1=scan(name)
    gap=55
    # Four quarters of the SAME strip. 100% y/native pixel scale for long leaves,
    # no local contrast enhancement. Left-to-right reading order, each pane top-to-bottom.
    W,H=I.size
    H4=math.ceil(H/4)
    OUT=Image.new('RGB',((W+gap)*4+4,H4+36),'#f5f6f9');d=ImageDraw.Draw(OUT)
    for k in range(4):
        lo,hi=min(k*H4,H-1),min((k+1)*H4,H)
        x=4+k*(W+gap)
        C=I.crop((0,lo,W,hi))
        OUT.paste(C,(x,24))
        d.text((x,2),f'{ids[name]} | {k+1}/4',fill='black')
        d.line((x+W//2,18,x+W//2,23),fill='#0b5799',width=1)
        d.line((x+W//2,H4+24,x+W//2,H4+30),fill='#0b5799',width=1)
        for j in range(0,101):
            pix=round((H-1)*j/100)
            if lo<=pix<hi:
                Y=pix-lo+24
                d.line((x+W+1,Y,x+W+7,Y),fill='#426d9e')
                if j%5==0:
                    d.text((x+W+9,Y-4),f'{j}%',fill='#426d9e')
    OUT.save(od/f'strip-{ids[name]}.png')

for idx,names in enumerate([random_ids[i:i+5] for i in range(0,len(random_ids),5)],1):
    H,W=1050,138
    gap=24
    out=Image.new('RGB',((W+gap)*len(names)+8,H+35),'white');d=ImageDraw.Draw(out)
    for j,name in enumerate(names):
        x=7+j*(W+gap)
        d.text((x+7,5),ids[name],fill='black')
        I,y0,y1=scan(name)
        out.paste(I.resize((W,H),Image.Resampling.LANCZOS),(x,24))
        for k in range(11):
            b=round((H-1)*k/10)+24
            d.line((x+W,b,x+W+6,b),fill='#7891a0')
            d.text((x+W+6,b-4),str(10*k),fill='#174971')
    out.save(od/f'overview-{idx}.jpg',quality=93)

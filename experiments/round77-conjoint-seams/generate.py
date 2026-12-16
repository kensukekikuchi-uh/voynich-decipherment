"""Generate crop plates around manually located true-leaf gutter; do not redistribute resulting pictures."""
from pathlib import Path
import argparse,csv,itertools,random,hashlib
from PIL import Image,ImageDraw
import numpy as np
p=argparse.ArgumentParser()
p.add_argument('--input',default='inputs')
p.add_argument('--out',default='plates')
p.add_argument('--geom',default='GEOMETRY.tsv')
a=p.parse_args()
input_=Path(a.input)
out=Path(a.out);out.mkdir(exist_ok=True)
rows={}
for z in csv.DictReader(open(a.geom),delimiter='\t'):
    n,s=z['canvas'],z['side']
    vals=tuple(map(int,[z[key] for key in ('y0','y1','x_y0','x_third','x_twothirds','x_y1')]))
    for ss in ('V','R') if s=='C' else (s,):
        rows[n,ss]=vals
        assert Path(input_/(n+'.jpg')).exists()
def read(n):
    return np.asarray(Image.open(input_/(n+'.jpg')).convert('RGB'))
def strips(n,s,H=600,W=87,span=540,margin=12):
    im=read(n)
    y0,y1,*crease=rows[n,s]
    y=np.rint(np.linspace(y0,y1,H)).astype(int)
    x=np.interp(y,np.linspace(y0,y1,4),crease)
    dd=np.linspace(-span,-margin,W) if s=='V' else np.linspace(margin,span,W)
    xx=np.clip(np.rint(x[:,None]+dd).astype(int),0,im.shape[1]-1)
    return im[y[:,None],xx]
V=['f10v','f33v','f58v','f76v','f78v']; R=['f15r','f40r','f65r','f83r','f81r']
face=[('f10v','f11r'),('f33v','f34r'),('f76v','f77r'),('f78v','f79r')]
all_bio=list(itertools.product(V[:3],R[:3]))+list(itertools.product(V[3:],R[3:]))
maps=list(itertools.product(['hm-Greece','hm-Africa'],repeat=2))
rest=[x for x in itertools.product(V,R) if x not in all_bio]
mix=all_bio+face+maps+rest
random.Random(773211).shuffle(mix)
# Panel key records anonymous IDs. No categories printed on the panels.
by={z:str(i+1).zfill(2) for i,z in enumerate(mix)}
def plot_pairs(pairs,outfile):
    H,W,G=600,90,8
    plate=Image.new('RGB',(len(pairs)*(2*W+G+34),H+35),'#f5f6f9')
    d=ImageDraw.Draw(plate)
    for j,(l,r) in enumerate(pairs):
        x=j*(2*W+G+34)+6
        d.text((x+20,3),by[l,r],fill='black')
        plate.paste(Image.fromarray(strips(l,'V',H,W)),(x,26))
        plate.paste(Image.fromarray(strips(r,'R',H,W)),(x+W+G,26))
        for i in range(11):
            yy=round(i*(H-1)/10)+26
            d.text((x+2*W+G+1,yy-4),str(i*10),fill='#3f5270')
            d.line((x+W+1,yy,x+W+G-1,yy),fill='#294d82',width=1)
    plate.save(outfile)
sets=[sorted([z for z in mix if z in all_bio+face+maps],key=by.get), sorted(rest,key=by.get)]
for i,Z in enumerate(sets):
    for j in range(0,len(Z),5):plot_pairs(Z[j:j+5],out/f"pairs-{i+1}{chr(97+j//5)}.png")
with open(out/'key.tsv','w') as O:
    O.write('id\tleft\tright\tclass\n')
    for l,r in mix:
        kind='map-same' if l==r else 'map-swap' if (l,r) in maps else 'present-only' if (l,r) in face else ('published+present' if l=='f58v' else 'known-internal' if l=='f78v' else 'published') if V.index(l)==R.index(r) else 'matched-genre-cross' if (l,r) in all_bio else 'cross-genre'
        print(by[l,r],l,r,kind,sep='\t',file=O)
# Separate seam close-ups. Each contains the actual bend, including narrow possibly neighboring-leaf image.
cuts={'stain':('f10v','f15r','f11r',1200,2220),'petal':('f33v','f40r','f34r',100,860),
      'leaf':('f58v','f65r',None,690,1400),'arm':('f76v','f83r','f77r',85,795),
      'stream':('f78v','f81r','f79r',1660,2480)}
for name,(l,r,other,lo,hi) in cuts.items():
    vals=[(l,'V'),(r,'R')]+([(other,'R')] if other else [])
    H,W=620,402
    C=Image.new('RGB',(len(vals)*W,663),'#f4f6fa');d=ImageDraw.Draw(C)
    for j,(n,s) in enumerate(vals):
        y0,y1,*X=rows[n,s]
        im=read(n)
        # Native y shown, comparing with normalized page height elsewhere.
        ys=np.rint(np.linspace(lo,hi,H)).astype(int)
        cs=np.interp(ys,np.linspace(y0,y1,4),X)
        # Keep true paper side majority and up to about 150px folded facing sliver.
        dr=np.linspace(-530,150,W-19) if s=='V' else np.linspace(-150,530,W-19)
        C.paste(Image.fromarray(im[ys[:,None],np.clip(np.rint(cs[:,None]+dr).astype(int),0,im.shape[1]-1)]),(j*W,24))
        crease_x=int(j*W+np.argmin(abs(dr)))
        d.text((j*W+8,4),f'{n}: native y/color; bend estimated',fill='black')
        for q,yy in enumerate(ys):
            if q%24<7:d.line((crease_x,q+24,crease_x,q+24),fill='#3691ff',width=1)
        for Y in range(((lo+49)//50)*50,hi,50):
            sy=np.argmin(abs(ys-Y))+24
            d.text((j*W+W-26,sy),str(Y),fill='#17394a')
        d.text((j*W+6,647),'blue ticks: provisional native fold',fill='#145067')
    C.save(out/f'focus-{name}.jpg',quality=96)

"""Raised-resolution sensitivity windows around two published motif classes; adjacent photos are not held trials."""
from PIL import Image,ImageDraw
import numpy as np
from pathlib import Path
import random,csv,sys
D=Path(sys.argv[1] if len(sys.argv)>1 else 'inputs')
O=Path(sys.argv[2] if len(sys.argv)>2 else 'detail');O.mkdir(exist_ok=True)
G={r['canvas']:[int(r[k]) for k in ('y0','y1','x_y0','x_third','x_twothirds','x_y1')] for r in csv.DictReader(open('GEOMETRY.tsv'),delimiter='\t')}
def N(n):return np.asarray(Image.open(D/(n+'.jpg')))
def take(n,side,lo,hi,H,W,dist=(12,260)):
    im=N(n); y0,y1,*g=G[n]
    Y=np.rint(y0+(y1-y0)*np.linspace(lo,hi,H)).astype(int)
    x=np.interp(Y,np.linspace(y0,y1,4),g)
    d0,d1=dist
    off=np.linspace(-d1,-d0,W) if side=='V' else np.linspace(d0,d1,W)
    X=np.rint(x[:,None]+off).astype(int)
    I=im[Y[:,None],np.clip(X,0,im.shape[1]-1),:].copy()
    I[(X<0)|(X>=im.shape[1])]=[226,228,233]
    return Image.fromarray(I)
sets={
 'ps':(.060,.205,[('f33v','f15r'),('f33v','f40r'),('f33v','f65r'),('f33v','f34r')]),
 'ts':(.458,.655,[('f78v','f83r'),('f78v','f81r'),('f76v','f81r'),('f78v','f79r')]),
 'as':(.007,.143,[('f76v','f83r'),('f76v','f77r'),('f76v','f81r'),('f78v','f83r')])
}
R=random.Random(773217)
with open(O/'focus-key.tsv','w') as f:
    print('sheet\tID\tleft\tright\tstart_%\tend_%',file=f)
    for sheet,(lo,hi,pairs) in sets.items():
        pairs=list(pairs);R.shuffle(pairs)
        H,W,g=550,148,8
        C=Image.new('RGB',(len(pairs)*(2*W+g+30),H+34),'#f5f6f9');d=ImageDraw.Draw(C)
        for i,(l,r) in enumerate(pairs,1):
            X=(i-1)*(2*W+g+30)+2
            C.paste(take(l,'V',lo,hi,H,W),(X,24));C.paste(take(r,'R',lo,hi,H,W),(X+W+g,24))
            d.text((X+10,4),str(i).zfill(2),fill='black')
            for j in range(100):
                t=j/100
                if not lo<t<hi:continue
                Y=round((t-lo)/(hi-lo)*(H-1))+24
                d.line((X+W,Y,X+W+g-1,Y),fill='#517298')
                if j%2==0:
                    d.text((X+2*W+g+2,Y-4),str(j),fill='#174668')
            print(sheet,str(i).zfill(2),l,r,lo*100,hi*100,sep='\t',file=f)
        C.save(O/f'{sheet}.png')
alt=[
 ('f14v','f15r',1240,2230),
 ('f39v','f40r',315,723),
 ('f82v','f83r',96,500)]
for l,r,y,Y in alt:
    L=N(l);M=N(r)
    left=Image.fromarray(L[y:min(Y,len(L)),L.shape[1]-425:,:])
    right=Image.fromarray(M[y:min(Y,len(M)),:345,:])
    h=681
    z=Image.new('RGB',(646,h+26),'#f7f8f9');d=ImageDraw.Draw(z)
    z.paste(left.resize((352,h)),(2,24));z.paste(right.resize((263,h)),(367,24))
    d.text((5,2),l+f' x={L.shape[1]-425} to {L.shape[1]}; y={y}–{Y}',fill='black')
    d.text((367,2),r+f' x=0–345, y={y}–{Y}',fill='black')
    for yy in range((y//50+1)*50,Y,50):
      b=round((yy-y)/(Y-y)*h)+24
      d.text((354,b),str(yy),fill='#316389')
    z.save(O/f'sliver-{l}-{r}.png')

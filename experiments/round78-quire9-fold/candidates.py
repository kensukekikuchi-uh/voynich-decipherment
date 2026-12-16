"""Display independent supporting annotations and calculate—not optimize—position correspondence."""
from pathlib import Path
import csv,math
from PIL import Image,ImageDraw
import numpy as np, sys
D=Path(__file__).resolve().parent
I=Path(sys.argv[1] if len(sys.argv)>1 else 'inputs')
O=Path(sys.argv[2] if len(sys.argv)>2 else 'detail');O.mkdir(exist_ok=True)
def csvfile(n,key):
    with open(D/n) as f:return {r[key]:r for r in csv.DictReader(f,delimiter='\t')}
F=csvfile('FOLDS.tsv','name')
C=csvfile('SCAN1.tsv','id')
fixed=[('R0','V0'),('R1','V1'),('R2','V2'),('R3','V3'),('R4','V4'),('R5','V5'),('R6','V6'),('R7','V7'),('R8','V8')]
def read(n):
    row=C[n]; side=row['side'];G=F[f'67{side}-mid']
    x0,y0,x1,y1=[int(row[k]) for k in ('x0','y0','x1','y1')]
    gy0,gy1=[int(G[k]) for k in ('y0','y1')]
    X=(x0+x1)/2;Y=(y0+y1)/2
    ridge=np.interp(Y,np.linspace(gy0,gy1,5),[int(G[f'x_{s}']) for s in ('0','25','50','75','100')])
    return side,(x0,y0,x1,y1),(Y-gy0)*100/(gy1-gy0),X-ridge
def make_closeup():
    W,H,G=270,166,5
    out=Image.new('RGB',(W*3,(H*3)+8),'#f0f5f9');d=ImageDraw.Draw(out)
    im={s:Image.open(I/(f'f67{s}.jpg')) for s in ('r','v')}
    for j,pair in enumerate(fixed):
        col,row=j%3,j//3
        for i,n in enumerate(pair):
            g,b,p,xoff=read(n)
            x,y,X,Y=b;xc=(x+X)//2;yc=(y+Y)//2
            P=(xc-56,yc-62,xc+56,yc+66)
            E=im[g].crop(P)
            dx=2+col*W+i*132;dy=24+row*H
            out.paste(E,(dx,dy));d.rectangle((dx+x-P[0],dy+y-P[1],dx+X-P[0],dy+Y-P[1]),outline='#267dcc',width=1)
            d.text((dx,dy-16),f'{n} {p:.1f}%',fill='#184e72')
    out.save(O/'detail-67.png')

def compare():
    print('r_id\tr_kind\tr_y_pc\tr_x_delta\tv_id\tv_kind\tv_y_pc\tv_x_delta\tabs_y_diff_pc\tresidual_x_mirror\tpass_.75\tpass_1.5\tpass_3')
    for a,b in fixed:
        _,__,y1,x1=read(a)
        _,__,y2,x2=read(b)
        delta=abs(y1-y2)
        print(a,C[a]['kind'],f'{y1:.2f}',f'{x1:.1f}',b,C[b]['kind'],f'{y2:.2f}',f'{x2:.1f}',f'{delta:.2f}',f'{abs(x1+x2):.1f}',*(int(delta<=t) for t in (.75,1.5,3)),sep='\t')
if __name__=='__main__':
    if all((I/f'f67{s}.jpg').exists() for s in ('r','v')):make_closeup()
    compare()

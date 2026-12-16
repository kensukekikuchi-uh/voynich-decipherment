"""Map current example solely from bounding edges, not by fitting the six hypothesis marks."""
import csv, math, sys
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
D=Path(__file__).resolve().parent
I=Path(sys.argv[1] if len(sys.argv)>1 else 'inputs')
O=Path(sys.argv[2] if len(sys.argv)>2 else 'detail')
O.mkdir(exist_ok=True)
m={r['name']:r for r in csv.DictReader(open(D/'FOLDS.tsv'),delimiter='\t')}
a,b=8,828 # left/bottom and right/top of the horizontally rotated paper zone in Dulov figure 1, not marks
S=list(csv.DictReader(open(D/'DULOV-BINDERS.tsv'),delimiter='\t'))
C=Image.new('RGB',(1200,408),'#f5f8fb')
d=ImageDraw.Draw(C)
print('id\tx_author\tpct_main\tpct_if_ends_pm8px_min\tpct_if_ends_pm8px_max\ty67r\ty67v\tpreseen_candidate')
for i,row in enumerate(S):
    u=int(row['u_in_author_figure'])
    T=(b-u)/(b-a)
    rng=[(b+db-u)/(b+db-a-da) for da in (-8,0,8) for db in (-8,0,8)]
    ys=[]
    for k,s in enumerate('rv'):
        r=m[f'67{s}-mid']
        y0,y1=[int(r[z]) for z in ('y0','y1')]
        y=round(y0+T*(y1-y0));ys.append(y)
        x=round(float(np.interp(y,np.linspace(y0,y1,5),[int(r[f'x_{p}']) for p in (0,25,50,75,100)])))
        R=Image.open(I/f'f67{s}.jpg').crop((x-80,y-68,x+80,y+68))
        X=i*200+8;Y=k*198+29
        C.paste(R,(X,Y))
        d.text((X,Y-21),f"{row['id']} {s} y={y} ({T*100:.1f}%)",fill='#245473')
        d.text((X,Y+141),f'x around fold {x}',fill='#245473')
        d.line((X+80,Y-3,X+80,Y),fill='#4478c8',width=2)
        d.line((X+80,Y+136,X+80,Y+140),fill='#4478c8',width=2)
        d.line((X-3,Y+68,X,Y+68),fill='#4478c8',width=2)
    print(row['id'],u,*(f'{100*t:.2f}' for t in (T,min(rng),max(rng))),*ys,row['stage1_candidate'],sep='\t')
C.save(O/'mapped-six.png')

from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import csv,random,sys
I=Path(sys.argv[1] if len(sys.argv)>1 else 'inputs')
O=Path(sys.argv[2] if len(sys.argv)>2 else 'plates')
O.mkdir(exist_ok=True)
S=list(csv.DictReader(open('SIDES.tsv'),delimiter='\t'))
random.Random(790713).shuffle(S)
def region(row):
    key=row['canvas'];mode=row['side']
    p=Image.open(I/(key+'.jpg'))
    w,h=p.size
    t=round(w*.18) if key!='f68r' else round(h*.16)
    x0,x1=(w-t,w) if mode=='V' else (0,t)
    return p,x0,x1,h
K={}
for i,r in enumerate(S,1):K[r['canvas']]=f'{i:02d}'
with open(O/'key.tsv','w') as f:
    o=csv.writer(f,delimiter='\t',lineterminator='\n')
    o.writerow(('id','canvas','side','role','x0','x1','height'))
    for row in S:
        p,x0,x1,h=region(row)
        o.writerow((K[row['canvas']],row['canvas'],row['side'],row['role'],x0,x1,h))
def draw(strips,out,colour=False):
    W,H=187,1040;gap=63
    C=Image.new('RGB',((W+gap)*len(strips)+5,H+44),'#f3f7fa')
    d=ImageDraw.Draw(C)
    for j,r in enumerate(strips):
        z=K[r['canvas']];p,x0,x1,h=region(r)
        x=j*(W+gap)+7
        g=p.crop((x0,0,x1,h)).resize((W,H),Image.Resampling.LANCZOS)
        if not colour:g=ImageOps.grayscale(g)
        d.text((x+8,2),z,fill='#182a3e')
        C.paste(g,(x,24))
        for i in range(21):
            y=round((H-1)*i/20)+24
            d.line((x+W,y,x+W+8,y),fill='#496893')
            if i%2==0:d.text((x+W+10,y-5),str(i*5)+'%',fill='#21456c')
        for i in range(5):
            x_=x+round((W-1)*i/4)
            d.line((x_,H+24,x_,H+28),fill='#496893')
            d.text((x_-5,H+29),str(round(x0+i*(x1-x0)/4)),fill='#2f4863')
    C.save(out)
for i in range(0,len(S),4):draw(S[i:i+4],O/f'gray-{i//4+1}.png')
P={r['canvas']:r for r in S}
# Target-only grey strips retain original y but increase horizontal size around the exact claimed loci.
for i,names in enumerate([['f13r','f11v'],['f75r','f73v'],['f65r','f58v'],['f14r','f13v'],['f76r','f75v']],1):
    draw([P[n] for n in names],O/f'pairgray-{i}.png')
    draw([P[n] for n in names],O/f'paircolor-{i}.png',True)

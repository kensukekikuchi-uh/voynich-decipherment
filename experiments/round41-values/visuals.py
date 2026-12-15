"""Coordinate-preserving source panels; no inpainting or glyph restoration."""
from PIL import Image,ImageDraw
import numpy as np,random,os,json,sys
from pathlib import Path
D=Path(os.environ['VOY_MARG_DATA'])
def rotate_strip(pic,cx,cy,rmin,rmax,lo,hi):
    a=np.asarray(pic)
    t=np.linspace(np.deg2rad(lo),np.deg2rad(hi),int(np.deg2rad(hi-lo)*0.5*(rmin+rmax)))
    r=np.arange(rmax,rmin,-1)[:,None]
    xx=np.rint(cx+r*np.sin(t)).astype(int)
    yy=np.rint(cy-r*np.cos(t)).astype(int)
    return Image.fromarray(a[yy,xx])
def signs():
    a=Image.open(D/'m40ring.jpg'); b=Image.open(D/'1006106.jpg')
    parts=[]
    for j,(dx,dy,mx,my) in enumerate([(99,42,326,52),(196,58,391,60),(198,28,398,24),(92,18,266,33)]):
        for g,x,y in [('D',dx,dy),('M',mx,my)]:
            c=rotate_strip(a,968,1110,645,879,-55+90*j,53+90*j)
            X=round(x/918*c.width);Y=round(y/105*170+6)
            parts.append((f'Q{j+1}{g}',c.crop((X-31,Y-46,X+31,Y+60))))
    for name,X,Y in [('X',1164,1410),('D1',392,1386),('D2',700,1394),('M1',725,541)]:
        parts.append((name,b.crop((X-31,Y-46,X+31,Y+60))))
    random.Random(412266).shuffle(parts)
    out=Image.new('RGB',(4*157,3*237),'white');draw=ImageDraw.Draw(out)
    for i,(name,sub) in enumerate(parts):
        L=(i%4)*157;T=(i//4)*237
        out.paste(sub.resize((124,212),Image.Resampling.LANCZOS),(L+15,T+19))
        draw.text((L+68,T+2),'%02d'%(i+1),fill='black')
    out.save(D/'m41signs.png')
    print(json.dumps([name for name,sub in parts]))
def wheels():
    rows=[[32,791,1009,300,582],[40,780,1360,340,610],[34,754,973,341,590],[36,765,786,302,589],[41,746,1298,322,617],[42,699,1271,329,600],[44,765,876,301,596]]
    for i,cx,cy,ri,ro in rows:
        for d in [1,2] if i in [32,40,41] else [1]:
            img=Image.open(D/(('m41v' if d==1 else 'm41full')+str(i)+'.jpg'))
            for lo,hi in [(-94,70),(48,315)]:
                rotate_strip(img,d*cx,d*cy,d*ri,d*ro,lo,hi).save(D/f'wheel_{i}_{d}_{lo}.png')
if __name__=='__main__':
    if '--wheels' in sys.argv:wheels()
    else:signs()

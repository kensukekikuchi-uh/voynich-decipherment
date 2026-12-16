#!/usr/bin/env python3
"""Local paired color/geometry check. No modifications to source photographs."""
from pathlib import Path
import hashlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage, signal

NAMES = ('f11v','f13r','f13v','f14r','f58v','f65r','f68r','f73v','f75r','f75v','f76r')
p = Path(sys.argv[1]) if len(sys.argv)>1 else Path('inputs')
S=3
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def get(f):return np.asarray(Image.open(p/(f+'.jpg')).convert('RGB'))
def axis(a):
    return ndimage.gaussian_filter(a[:,:,0].astype('float32') - a[:,:,1].astype('float32'),sigma=2.2)
def sample(a,xy,sz,scale=(1,1)):
    x,y = xy
    nx,ny=sz
    xs = x+np.arange(nx)*S*scale[0]
    ys = y+np.arange(ny)*S*scale[1]
    return ndimage.map_coordinates(a,np.meshgrid(ys,xs,indexing='ij'),order=1,prefilter=False)
def ncc(a,b):
    return np.corrcoef(a.ravel(),b.ravel())[0,1]
def sums(a,h,w):
    a = np.pad(a,((1,0),(1,0))).cumsum(axis=0,dtype=np.float64).cumsum(axis=1)
    return a[h:,w:]-a[:-h,w:]-a[h:,:-w]+a[:-h,:-w]
def green(a,coords,dr,db):
    x0,y0,x1,y1=coords
    c=a[y0:y1,x0:x1].astype('int16')
    mask=(c[:,:,1]-c[:,:,0]>=dr)&(c[:,:,1]-c[:,:,2]>=db)
    lab, n=ndimage.label(mask,np.ones((3,3),dtype=int))
    counts=np.bincount(lab.ravel())[1:]
    return mask.size,int(mask.sum()),int(counts[counts>=6].sum()),int((counts>=6).sum()),int(counts.max(initial=0))

A=get('f13r'); ref=axis(A)
# Half open, with the last lattice point included if strictly before the end.
x1,x2,yt,y2,yh,y3=0,69,935,1262,1275,1413
wx=x2-x1
hx1=y2-yt
hold=sample(ref,(x1,yh),(wx//S,(y3-yh)//S))
print('file\twidth\theight\tsha256')
for f in NAMES:
    im=Image.open(p/(f+'.jpg'))
    print(f, *im.size, sha(p/(f+'.jpg')),sep='\t')
print('\nalignment\ttrain_ncc\tholdout_ncc\tmain_x\tmain_y\tsx\tsy\thold_y')
for f in ('f11v','f13v','f73v','f75v','f58v'):
    gray=axis(get(f)); hh,ww=gray.shape
    x0=int(.82*ww); xend=ww-110
    yt0=int((.251-.055)*hh); yt1=int((.251+.055)*hh)
    sea=gray[yt0:yt1+380:S,x0:xend:S]
    best=None
    for sx in np.arange(0.8,1.40001,0.05):
        for sy in np.arange(.90,1.100001,.025):
            nx=1+int((wx-1)*sx//S); ny=1+int((hx1-1)*sy//S)
            tt=sample(ref,(x1,yt),(nx,ny),(1/sx,1/sy))
            kernel=(tt-tt.mean()).astype(np.float64)
            dots=signal.correlate(sea.astype(np.float64),kernel,mode='valid',method='fft')
            n=nx*ny; al=sums(sea,ny,nx); ald=sums(sea.astype(np.float64)**2,ny,nx)
            norms=np.sqrt(np.maximum(ald-al**2/n,1e-30)*np.sum(kernel**2))
            mat=dots/norms
            mat=mat[:1+(yt1-yt0)//S]
            yy,xx=np.unravel_index(np.argmax(mat),mat.shape)
            rec=(mat[yy,xx],x0+xx*S,yt0+yy*S,round(sx,4),round(sy,4))
            if best is None or rec[0]>best[0]: best=rec
    val,x,y,sx,sy=best
    dy=y+(yh-yt)*sy
    ch=sample(gray,(x,dy),(wx//S,(y3-yh)//S),(sx,sy))
    print(f,f"{val:.6f}",f"{ncc(hold,ch):.6f}",x,y,sx,sy,round(dy,3),sep='\t')

print('\nzone\tx0 y0 x1 y1\tdiffRG,diffGB\tnpx\tmatching\tcomponent_sum\tcomponents\tlargest_component')
regions=(
 ('f13r','raw-fraction',(0,894,79,1415)),
 ('f13r','band-core',(97,894,166,1415)),
 ('f13r','band-expanded',(88,894,176,1415)),
 ('f13r','own-near',(184,946,257,1433)),
 ('f13r','own-near-xminus12',(172,946,245,1433)),
 ('f13r','own-near-xplus12',(196,946,269,1433)),
 ('f11v','facing-lobes',(2570,946,2670,1455)),
 ('f13r','primary-leaf-positive',(750,1950,1750,2750)),
)
for f,n,box in regions:
    rgb=A if f=='f13r' else get(f)
    for dr,db in ((5,8),(15,18),(0,0)):
        print(n,' '.join(map(str,box)),f'{dr},{db}',*green(rgb,box,dr,db),sep='\t')

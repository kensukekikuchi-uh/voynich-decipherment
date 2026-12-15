from PIL import Image,ImageOps,ImageFilter
import numpy as np
from scipy.signal import fftconvolve
from pathlib import Path
from math import cos,sin,radians
YAN='/tmp/voy_cipher/next/fraw/1006219.jpg'
img=ImageOps.grayscale(Image.open(YAN))
PROBES={ 'd':((721,231,890,420),(535,80,1035,740)), 'e':((1130,161,1242,360),(2330,110,2790,650)) }

def edges(im):
 a=np.asarray(im.filter(ImageFilter.GaussianBlur(2.0)),dtype=np.float64)
 return a-np.asarray(im.filter(ImageFilter.GaussianBlur(12.0)),dtype=np.float64)
for n,(tb,rb) in PROBES.items():
 src=ImageOps.grayscale(Image.open('hoschel-'+n+'.jpg'))
 needle=src.crop(tb)
 hays=img.crop(rb); Y=edges(hays); best=[]
 for s in np.linspace(1.12,1.83,25):
  bp=needle.resize((round(needle.width*s),round(needle.height*s)))
  for r in (-5,-2.5,0,2.5,5):
   Q=edges(bp.rotate(r,fillcolor=235,resample=Image.Resampling.BICUBIC))[6:-6,6:-6]; Q-=Q.mean()
   cov=fftconvolve(Y,Q[::-1,::-1],mode='valid'); mask=np.ones(Q.shape); summ=fftconvolve(Y,mask,mode='valid'); sumq=fftconvolve(Y*Y,mask,mode='valid');
   denom=np.sqrt((np.maximum(sumq-summ*summ/np.size(Q),1)*np.sum(Q*Q))); out=cov/denom
   j,k=np.unravel_index(out.argmax(),out.shape)
   center=(k+rb[0]+Q.shape[1]/2+0.0,j+rb[1]+Q.shape[0]/2+0.0)
   best.append((float(out[j,k]),float(s),r,center,Q.shape))
 print(n,sorted(best,reverse=True)[:6])
 score,s,r,xy,q=sorted(best,reverse=True)[0]; sx,sy=sum(tb[::2])/2,sum(tb[1::2])/2; c=cos(radians(r))*s; sn=sin(radians(r))*s
 def trans(x,y):return xy[0]+c*(x-sx)+sn*(y-sy),xy[1]-sn*(x-sx)+c*(y-sy)
 for pos in ([(1000,480),(1020,500),(1100,510),(1100,560),(1100,645),(1130,730),(1007,410)] if n=='d' else [(70,368),(190,368),(280,373),(425,393),(510,405),(635,405),(900,420),(120,480),(120,520),(120,555)]):print(n,pos,tuple(round(t,1) for t in trans(*pos)))

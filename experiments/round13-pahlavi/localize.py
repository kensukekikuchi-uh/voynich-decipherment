"""Localize printed image pieces in Yale originals. Never score words by image.
Fast first pass: reduced dark-ink, 5 deg and fixed scales; keep peaks distinct
in location. Refine normalized rotation+scale. No free elastic warping.
"""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy import ndimage as ni, optimize,fft,signal
import os,io,tarfile,json,math,sys
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
O=D/'m13s'
G=json.loads((H/'geometry.json').read_text())['data']
C=json.loads((H/'crops.json').read_text())
T=json.loads((H/'targets.json').read_text())
P=Image.open(io.BytesIO(tarfile.open(D/'m13phrsrc.tar.gz').extractfile('appA.jpg').read())).rotate(-90,expand=True)
scale0=0.27
def tight(k):
 p=np.asarray(P.crop(C[k]['box']).convert('L'),dtype=np.float32)
 p[:2]=255;p[-2:]=255
 mask=((p<237)&(p>18));u=np.nonzero(mask.sum(axis=0)>5)[0];v=np.nonzero(mask.sum(axis=1)>5)[0]
 p=p[v[0]:v[-1]+1,u[0]:u[-1]+1]
 return p
def ink(p):
 a=p[(p<237)&(p>18)]
 bg=np.percentile(a,70)
 dc=np.clip((bg-p)/(max(12,bg-np.percentile(a,3))),-.3,1.5)
 b=ni.gaussian_filter(np.where(p>=237,0.,dc),.7)
 return b
def imprint(p):
 b=ink(p)
 ix=np.where((p<237)&(p>18));v,u=ix[0]-p.shape[0]/2+.5,ix[1]-p.shape[1]/2+.5
 w=(b[ix]-np.mean(b[ix])).astype(float)
 return v,u,w/(np.linalg.norm(w)+1e-7)
def corrraw(src,img):
 v,u,w=imprint(img)
 xy=np.vstack([u,v])
 def score(x,ret=0):
  x0,y0,theta,ls=x
  sc=np.exp(ls)
  c,s=sc*np.cos(theta),sc*np.sin(theta)
  b=np.array([[s,c],[c,-s]])@xy
  b[0]+=y0;b[1]+=x0
  a=ni.map_coordinates(src,b,order=1,mode='constant',cval=0.)
  z=a-a.mean()
  return -float((z*w).sum()/(np.linalg.norm(z)+1e-7))
 return score
def approx(src,p):
 a=ni.zoom(src,scale0,order=1)
 h,w=a.shape
 shape=fft.next_fast_len(h+126),fft.next_fast_len(w+126)
 ma=ni.uniform_filter(a,26);va=ni.uniform_filter(a*a,26)-ma*ma
 norm=1/np.sqrt(np.maximum(va,0)+.004)
 center=a-ma
 A=fft.rfft2(center,shape)
 peak=np.full((h,w),-np.inf);idx=np.zeros((h,w),int)
 choices=[]
 for factor in (.54,.64,.75,.87,1.0,1.16,1.35,1.56,1.8,2.10):
  temp=ni.zoom(ni.gaussian_filter(ink(p),.42/(scale0*factor)),scale0*factor,order=1)
  if min(temp.shape)<4: continue
  temp=temp-ni.gaussian_filter(temp,max(temp.shape)/8)
  angles=range(0,360,5)
  filtered=np.zeros((len(angles),128,128),dtype='f')
  for k,th in enumerate(angles):
   kern=ni.rotate(temp,-th,reshape=True,order=1)
   ky,kx=kern.shape
   my,mx=(ky-1)//2,(kx-1)//2
   filtered[k,64-my:64-my+ky,64-mx:64-mx+kx]=kern[::-1,::-1]/(np.linalg.norm(kern)+1e-7)
   choices.append([th,factor])
  raw=fft.irfft2(A[None]*fft.rfft2(filtered,shape),shape)[:,64:h+64,64:w+64]*norm
  jm=raw.argmax(0);bm=raw.max(0);idx=np.where(bm>peak,jm+len(choices)-len(angles),idx)
  peak=np.maximum(peak,bm)
 out=[]
 for _ in range(12):
  j,i=np.unravel_index(peak.argmax(),peak.shape)
  th,factor=choices[idx[j,i]]
  out.append([i/scale0,j/scale0,np.radians(th),np.log(factor)])
  peak[max(0,j-9):j+10,max(0,i-9):i+10]=-np.inf
 return out
def get(src,p):
 low=ni.gaussian_filter(src,1.7)
 a=approx(low,p)
 lowfun=corrraw(low,p);fullfun=corrraw(src,p)
 found=[]
 for x in a:
  fix=np.array([[0.,0.,0.,0.],[4,0,0,0],[0,4,0,0],[0,0,.065,0],[0,0,0,.075]])
  r=optimize.minimize(lowfun,x,method='Nelder-Mead',options={'initial_simplex':x+fix,'maxiter':110,'xatol':.03})
  f=r.x
  found.append([-r.fun,f])
 ans=[]
 for v,x in sorted(found,key=lambda el:-el[0])[:3]:
  r=optimize.minimize(fullfun,x,method='Nelder-Mead',options={'initial_simplex':x+fix*.32,'maxiter':90,'xatol':.01})
  x0,y0,th,ls=r.x
  ans.append([round(float(-r.fun),4),round(float(x0),1),round(float(y0),1),round(float(np.degrees(th)%360),2),round(float(np.exp(ls)),4)])
 return sorted(ans,reverse=True)
def frame(name):
 f=O/(name+'-raw.png')
 p=np.array(Image.open(f).convert('L'),dtype='f')
 b=ni.gaussian_filter(p,10)
 dc=np.clip((b-p)/39,-.5,1.5)
 return ni.gaussian_filter(dc,.8)
def job(k):
 leaf=T[int(C[k]['rowcol'][:-1])-1][0]
 names=[leaf]
 if k in ['X02','X06','X08','X13']:names+=['f71v' if leaf=='f72r1' else 'f72r1']
 if k=='X15':names+=['f72v2','f72v3','f72r3']
 p=tight(k);out={}
 for name in names:
  src=frame(name)
  out[name]=get(src,p)
 (O/(k+'.json')).write_text(json.dumps(out))
 print(k,[(n,v[0]) for n,v in out.items()],flush=True)
if __name__=='__main__':
 import concurrent.futures
 with concurrent.futures.ProcessPoolExecutor(max_workers=3) as e:
  list(e.map(job,sys.argv[1:] or list(C)))


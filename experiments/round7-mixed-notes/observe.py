#!/usr/bin/env python3
"""MS 408 top marginal notes. Read-only observation, no synthesis, alphabet assignment or tuning to f116v.
Usage: VOY_MARG_DATA=... python3 observe.py [--fetch] [--reader]
"""
import os,sys,json,re,hashlib
from pathlib import Path
from urllib.request import urlopen
H=Path(__file__).resolve().parent
D=Path(os.environ.get("VOY_MARG_DATA",H/"inputs")).resolve()
def digest(x):return hashlib.sha256(x).hexdigest()
urls={
 "mn-17-mnf.jpg": "https://drive.google.com/uc?export=download&id=1vG_-oLxf1ChLhI2s5NlvQcu8JsHJRTen",
 "mn-17-ink.jpg": "https://drive.google.com/uc?export=download&id=1C7Z2sythCjTy6BoPBmUlfYIo0ckzX7dC",
 "mn-116-pca.jpg": "https://drive.google.com/uc?export=download&id=17sE8Ifw9BTG2zBN721R-NKGoXiCi9Ros",
 "mn-116-psc.jpg": "https://drive.google.com/uc?export=download&id=1UBQfNp3pm8KfGjGCcAOCV1QXF_qQdjyE"
}
urls.update({str(n)+'.jpg':'https://collections.library.yale.edu/iiif/2/%d/full/full/0/default.jpg'%n for n in (1006106,1006107,1006277)})
urls.update({f:'https://www.voynich.nu/data/'+f for f in ['ZL3b-n.txt','RF1b-er.txt','IT2a-n.txt','VT0e-n.txt']})
if '--fetch' in sys.argv:D.mkdir(parents=True,exist_ok=True)
records={}
for name,url in urls.items():
 p=D/name
 if not p.exists() and '--fetch' in sys.argv:
  b=urlopen(url,timeout=100).read()
  if name.endswith('jpg') and b[:2]!=b'\xff\xd8':raise SystemExit('No public JPEG returned for '+url)
  if name.endswith('.txt') and b'IVTFF' not in b[:1200]:raise SystemExit('No IVTFF returned for '+url)
  p.write_bytes(b)
 records[name]=dict(url=url,sha256=digest(p.read_bytes()))
if (H/'observations.json').exists():
 old=json.loads((H/'observations.json').read_text())['inputs']
 if old!=records:raise SystemExit('Input file(s) changed; archived result not replaced.')
os.chdir(D)
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter,uniform_filter,map_coordinates
from scipy.signal import fftconvolve
from scipy.optimize import least_squares
def hi(a):
    high=gaussian_filter(a,2.1)-gaussian_filter(a,10)
    return np.clip(high/np.sqrt(1+uniform_filter(high*high,41)), -2.5,2.5)
def ccmap(A,B):
    t=A-A.mean()
    sy,sx=t.shape
    num=fftconvolve(B,t[::-1,::-1],mode='valid')
    den=np.sqrt(np.maximum(1e-6,uniform_filter(B*B,t.shape)-uniform_filter(B,t.shape)**2)[sy//2:-sy//2+1,sx//2:-sx//2+1]*t.size*(t*t).sum())
    return num/den
v=np.array(Image.open('1006106.jpg').crop((0,0,2600,1520))).astype(float)
r=np.array(Image.open('1006107.jpg').transpose(Image.Transpose.FLIP_LEFT_RIGHT).crop((0,0,2600,1520))).astype(float)
def align(A,B,h=75,m=65,dx=15,dy=-24,xx=range(400,2210,160),yy=range(340,1150,160)):
    V=hi(A);R=hi(B)
    train=[];test=[]
    for j,y in enumerate(yy):
        for i,x in enumerate(xx):
            t=V[y-h:y+h,x-h:x+h];w=h+m
            cc=ccmap(t,R[y-dy-w:y-dy+w,x-dx-w:x-dx+w])
            iy,ix=np.unravel_index(cc.argmax(),cc.shape)
            (train if (i+j)%2==0 else test).append([x,y,dx+m-ix,dy+m-iy,float(cc.max())])
    X,Y,U,Z,C=np.transpose(train);K=np.stack([X*0+1,(X-1200)/1000,(Y-300)/1000],axis=-1)
    params=np.array([least_squares(lambda b:K@b-z,np.linalg.lstsq(K,z,rcond=None)[0],loss='soft_l1',f_scale=2.).x for z in (U,Z)]).T
    out=[]
    for x,y,ux,zy,peak in test:
        yy_,xx_=np.mgrid[y-h:y+h,x-h:x+h]
        est=np.stack([xx_*0+1,(xx_-1200)/1000,(yy_-300)/1000],axis=-1)@params
        u=xx_-est[:,:,0];t=yy_-est[:,:,1]
        box=V[y-h:y+h,x-h:x+h]
        pred=map_coordinates(R,(t,u),order=1)
        out.append([x,y,ux,zy,float(peak),float(np.corrcoef(pred.ravel(),box.ravel())[0,1]),float(np.linalg.norm(est[h,h,:]-[ux,zy]))])
    return params,np.array(train),np.array(out)
def sensitivity(xx_,yy_,out):
    band=hi(v[:,:,1])[172:245,700:1650]
    summary={}
    for red_delta in (40,49,60):
        red=(out[:,:,0]-out[:,:,1]>red_delta)&(out[:,:,1]<137)
        signal = [round(float(band[np.roll(red,dx,axis=1)].mean()),4) for dx in range(-200,201,5)]
        summary[str(red_delta)]=dict(mean_signal_at_zero=signal[40],n_at_or_darker=sum(x<=signal[40] for x in signal),n=len(signal),min_value=min(signal),dx_at_min=-200+5*int(np.argmin(signal)),F=int(red[:,735:850].sum()),G=int(red[:,867:925].sum()))
    return summary
def proj(params):
 yy_,xx_=np.mgrid[172:245,700:1650]
 est=np.stack([xx_*0+1,(xx_-1200)/1000,(yy_-300)/1000],axis=-1)@params
 out=np.stack([map_coordinates(r[:,:,c], (yy_-est[:,:,1],xx_-est[:,:,0]), order=1) for c in range(3)],-1)
 a=v[172:245,700:1650]
 red=(out[:,:,0]-out[:,:,1]>49)&(out[:,:,1]<137)
 columns=[(717,864),(882,967),(1000,1085),(1105,1170),(1198,1405),(1435,1550),(1567,1625)]
 def rco(aa,bb):return round(float(np.corrcoef(aa.ravel(),bb.ravel())[0,1]),4)
 def subcc(i,j):return rco(hi(v[:,:,i])[172:245,700:1650],map_coordinates(hi(r[:,:,j]), (yy_-est[:,:,1],xx_-est[:,:,0]),order=1))
 def shade(shift):
  blend=hi(v[:,:,1])[172:245,700:1650]
  return round(float(blend[np.roll(red,shift,axis=1)].mean()),4)
 return dict(sensitivity=sensitivity(xx_,yy_,out),red_n_by_group={k:int(red[:,x-700:y-700].sum()) for k,(x,y) in zip('ABCDEFG',columns)},cc=[subcc(i,i) for i in [0,1]],tone_shifts={str(t):shade(t) for t in [-100,-50,-25,0,25,50,100]})
def report():
 d={}
 for i,color in enumerate(('red','green','blue')):
  for flip in [True,False]:
   p,t,u=align(v[:,:,i],r[:,:,i] if flip else r[:,::-1,i])
   row=dict(affine=p.round(4).tolist(),n_train=len(t),n_test=len(u),median_test_ncc=float(np.median(u[:,5]).round(4)),
           median_dist_to_peak=float(np.median(u[:,6]).round(4)),n_above_point1=int((u[:,5]>.10).sum()),
           near_margin_center=[x for x in u[(u[:,1]==340)&(u[:,0]>=700)&(u[:,0]<=1650)].round(4).tolist()])
   if flip:row.update(proj(p))
   d[color+'_'+('mirrored' if flip else 'wrong_way')]=row
 return d
def segment(a,lo,from_x):
 b=((a<lo).sum(0)>=3)
 p=np.flatnonzero(np.diff(np.r_[False,b,False])).reshape(-1,2)
 g=[]
 for l,r_ in p:
  if g and l-g[-1][1]<13:g[-1][1]=r_
  else:g.append([l,r_])
 return [[int(l+from_x),int(rr+from_x)] for l,rr in g if rr-l>=6]
def reader():
 files={}
 for name,x,f,box in [
   ('S1-1.png','mn-17-ink.jpg',False,(1170,958,3470,1250)),
   ('S1-2.png','mn-17-mnf.jpg',False,(1170,958,3470,1250)),
   ('S2-1.png','mn-116-psc.jpg',True,(2460,1190,4520,1450)),
   ('S2-2.png','mn-116-pca.jpg',False,(2460,1190,4520,1450))]:
  im=Image.open(x)
  if f:im=im.transpose(Image.Transpose.ROTATE_180)
  im=im.crop(box)
  files[name]=dict(source=x,crop=box,rotate180=f,pixel_sha256=digest(im.tobytes()))
  if '--reader' in sys.argv:
   (D/'mn-reader').mkdir(exist_ok=True)
   im.save(D/'mn-reader'/name)
 return files
a=np.asarray(Image.open('mn-17-ink.jpg').convert('L').crop((1300,1040,3200,1160)))
b=np.asarray(Image.open('mn-116-psc.jpg').transpose(Image.Transpose.ROTATE_180).crop((2490,1230,4500,1392)))[:,:,1]
trans={}
for name in urls:
 if name.endswith('.txt'):
  trans[name]=[t for t in (D/name).read_text(encoding="latin1").splitlines() if t.startswith(('<f17r.13,@Lx>','<f116v.1,@Lx>'))]
out=dict(inputs=records,reader=reader(),left_to_right_ink_x_uncertain={str(t):segment(a,t,1300) for t in [20,30,40,45]},f116v_green_x_not_words={str(t):segment(b,t,2490) for t in [100,108,116,124]},Lx_at_designated_slots=trans,
 f17r_ordinary_reverse_diagnostic=report(),paired_vocabulary_on_f17r_manually_qualified=0,heldout_translation_test_performed=False)
(H/'observations.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print('sha256',digest((H/'observations.json').read_bytes()))


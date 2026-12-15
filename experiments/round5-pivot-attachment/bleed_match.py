from pathlib import Path
import json, sys, math
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.signal import correlate
P=Path(__file__).resolve().parent
def load(name):
 im=Image.open(P/'inputs'/name).convert('RGB');im.thumbnail((1100,750))
 return np.asarray(im,dtype='float64')
case={
 'chantilly':{
 'first':'chantilly-f11v-layout.jpg','opposite':'chantilly-f11r-layout.jpg',
 'samples':[[67,197],[217,122],[343,126],[194,193],[268,250],[379,194],[443,226],[450,295],[110,408],[161,452],[312,418],[344,512],[281,585]],
 'approx':[[1008,-1,0],[0,0,1]],'radius':16,'patch_halfwidth':16,'mode':'dark'
 },
 'f57':{
 'first':'yale57r-full.jpg','opposite':'yale57v-full.jpg',
 'samples':[[278,148],[224,207],[328,218],[220,294],[352,304],[91,550],[191,536],[345,581],[469,591],[399,465],[158,425],[421,382]],
 'approx':[[593,-.99,0],[-11,0,.99]],'radius':31,'patch_halfwidth':22,'mode':'pigment'
 }
}
def fields(a, mode):
 r,g,b=np.moveaxis(a,-1,0)
 if mode=='dark':
  im=255-(.3*r+.5*g+.2*b)
  return gaussian_filter(im,.85)-gaussian_filter(im,8)
 im=(.55*g+.45*b)-r
 return gaussian_filter(im,1.3)-gaussian_filter(im,10)
def pat(a,b,x,y,px,py,rad,s,sign=1):
 T=a[y-s:y+s+1,x-s:x+s+1][:,::-1].copy(); h,w=T.shape
 # positive source pigment contrast, or high-pass dark ink; zero mean template.
 T-=T.mean()
 L=b[py-rad-s:py+rad+s+1,px-rad-s:px+rad+s+1]
 if min(L.shape)<2*s+3:return None
 kernel=np.ones_like(T)
 sx=correlate(L,kernel,mode='valid')
 sq=correlate(L**2,kernel,mode='valid')
 nx=np.sqrt(np.maximum(sq-sx*sx/T.size,.01))
 q=sign*correlate(L,T,mode='valid')/nx/np.linalg.norm(T)
 iy,ix=np.unravel_index(np.argmax(q),q.shape)
 d=np.indices(q.shape)-np.array([iy,ix])[:,None,None]
 m=np.sum(d*d,axis=0)>49
 second=float(np.max(q[m])) if np.any(m) else -1.
 return [int(px-rad+ix),int(py-rad+iy),round(float(q[iy,ix]),5),round(float(q[iy,ix]-second),5)]
def fit(x,y):
 return np.linalg.lstsq(x,y,rcond=None)[0]
def dist(x,y,A): return np.linalg.norm(y-x@A,axis=1)
for name,c in case.items():
 A,B=(fields(load(c[k]),c['mode']) for k in ('first','opposite'))
 data=[]
 for x,y in c['samples']:
  px,py=np.rint(np.array(c['approx'])@np.array([1,x,y])).astype(int)
  result=pat(A,B,x,y,px,py,c['radius'],c['patch_halfwidth'])
  data.append([x,y,int(px),int(py),result])
 candidates=[d for d in data if d[4] is not None and d[4][2]>=.35 and d[4][3]>=.055]
 result={'plate_shape':{'first_xy':list(A.shape[::-1]),'opposite_xy':list(B.shape[::-1])},'candidate_thresholds':[.35,.055],'candidates_all':data,'pass_corr_margin':len(candidates)}
 if len(candidates)>=4:
  x=np.array([[1,r[0],r[1]] for r in candidates]); y=np.array([r[4][:2] for r in candidates])
  # Retain only an independent template subset whose placement agrees within 4 preview pixels with robust affine.
  import itertools
  h=np.array([fit(x[list(idx)],y[list(idx)]) for idx in itertools.combinations(range(len(x)),3)
              if abs(np.linalg.det(x[list(idx)]))>90])
  if len(h):
   scores=[dist(x,y,z) for z in h]
   keep=np.argmin([-1e3*sum(s<4)+sum(np.minimum(s,4)) for s in scores])
   ok=scores[keep]<4.
   if np.sum(ok)>=4:
    a=fit(x[ok],y[ok]); ix=list(np.flatnonzero(ok)); dloo=[float(np.linalg.norm(y[j]-x[j]@fit(x[[k for k in ix if k!=j]],y[[k for k in ix if k!=j]]))) for j in ix]
    result.update({'pass_affine':int(sum(ok)),'affine_XY':a.T.tolist(),'residual_preview_px':list(map(float,dist(x,y,a))),
                   'fit_landmarks_review_xy':[candidates[k] for k in ix],
                   'leave_one_out_preview_px':dloo})
 print(name,json.dumps(result))

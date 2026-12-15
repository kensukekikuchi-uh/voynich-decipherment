from pathlib import Path
import json, math, sys,itertools
import numpy as np
from PIL import Image,ImageOps,ImageDraw
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.signal import correlate
P=Path(__file__).resolve().parent
out=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vpivot');out.mkdir(exist_ok=True,parents=True)
def side(n, ms=False):
 im=ImageOps.exif_transpose(Image.open(P/'inputs'/n)).convert('RGB')
 nxy=im.size;im.thumbnail((1100,750))
 a=np.asarray(im,dtype='float64')
 return a,nxy
def channel(a):
 r,g,b=np.moveaxis(a,-1,0)
 # blue-background color derivatives differ; prefer luminance local pattern; don't model pigment identity.
 q=255-(.25*r+.55*g+.2*b)
 return gaussian_filter(q,.7)-gaussian_filter(q,9)
A,ya=side('yale70v1-full.jpg')
Y,X=np.indices(A.shape[:2])
c=channel(A)
pts=np.array([(337,160),(213,211),(476,215),(515,290),(493,405),(350,522),(196,421),(148,339),(209,375),(279,270),(421,282),(339,237),(342,416)])
def fit(xx,yy):return np.linalg.lstsq(xx,yy,rcond=None)[0]
result={}
for n in ['R13','R14']:
 B, native=side('lazarus-'+n+'.jpg')
 # approximate relation from outside leaf crop, mentioned in source notes. resampled for approximate equal-scale template search.
 b=map_coordinates(channel(B),[27+.83*Y,79+.818*X],order=1,mode='nearest')
 dat=[];ss=17;d=14
 for x,y in pts:
  T=c[y-ss:y+ss+1,x-ss:x+ss+1].copy();T-=T.mean()
  L=b[y-ss-d:y+ss+d+1,x-ss-d:x+ss+d+1]
  one=np.ones_like(T);x1=correlate(L,one,mode='valid');x2=correlate(L**2,one,mode='valid')
  q=correlate(L,T,mode='valid')/np.linalg.norm(T)/np.sqrt(np.maximum(x2-x1*x1/T.size,.01))
  yi,xi=np.unravel_index(np.argmax(q),q.shape)
  D=np.indices(q.shape)-np.array([yi,xi])[:,None,None];far=np.sum(D*D,axis=0)>40
  val=float(q[yi,xi]);margin=val-float(np.max(q[far]))
  bx=79+.818*(x-d+xi);by=27+.83*(y-d+yi)
  dat.append([int(x),int(y),float(bx),float(by),val,margin])
 ok=[r for r in dat if r[4]>=.43 and r[5]>=.06]
 x=np.array([[1,r[0],r[1]] for r in ok]);y=np.array([r[2:4] for r in ok])
 h=[fit(x[list(idx)],y[list(idx)]) for idx in itertools.combinations(range(len(x)),3) if abs(np.linalg.det(x[list(idx)]))>80]
 def distance(z):return np.linalg.norm(y-x@z,axis=1)
 h=min(h,key=lambda z:-1e3*sum(distance(z)<3)+sum(np.minimum(distance(z),3)))
 keep=np.flatnonzero(distance(h)<3)
 if len(keep)<5:raise ValueError('too few truly distributed pairs in '+n)
 Afit=fit(x[keep],y[keep])
 loo=[float(np.linalg.norm(y[j]-x[j]@fit(x[[k for k in keep if k!=j]],y[[k for k in keep if k!=j]]))) for j in keep]
 estimate={}
 for k,point in [('bright_fleck_exploratory',[1652,1645]),('approx_front_projected_opposite',[1748,1660])]:
  x0,y0=np.array(point)*np.array([A.shape[1]/2979,A.shape[0]/3700])
  Xp,Yp=np.array([1,x0,y0])@Afit
  x1=int(round(Xp*native[0]/B.shape[1]));y1=int(round(Yp*native[1]/B.shape[0]))
  estimate[k]={'msi_review_xy':[float(Xp),float(Yp)],'msi_exif_transposed_native_xy':[x1,y1]}
  im=ImageOps.exif_transpose(Image.open(P/'inputs'/('lazarus-'+n+'.jpg')))
  ww=140
  im.crop((x1-ww,y1-ww,x1+ww,y1+ww)).save(out/('lazarus-'+n+'-'+k+'.png'))
 result[n]={'source':n,'exif_transposed_size':native,'yale_to_transposed_ms_photo_affine_in_review_coordinates':Afit.T.tolist(),
     'same_side_anchor_candidates':len(dat),'used':len(keep),'loo_msi_review_px':loo,'max_native_loo_px':max(loo)*max(native[0]/B.shape[1],native[1]/B.shape[0]),
     'match_landmarks_review_xy':[ok[j] for j in keep], 'candidate_positions':estimate}
print(json.dumps(result,indent=2))

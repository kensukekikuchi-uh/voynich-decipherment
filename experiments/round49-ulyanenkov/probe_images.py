#!/usr/bin/env python3
"""Threshold-free normalized pixel template search on fixed printed figure crops."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
from scipy.signal import fftconvolve
import fitz,hashlib,io,json,sys
R=Path(sys.argv[1])
sha=lambda b:hashlib.sha256(b).hexdigest()
D=fitz.open(R/'paper.pdf')
assert sha((R/'paper.pdf').read_bytes())=='1d441e766342ae336a929251d528210c9b96379d5a66e5c3525093c2fe77b630'
def xref(i):
 z=D.extract_image(i)
 return Image.open(io.BytesIO(z['image'])).convert('L'),sha(z['image'])
def resize(im,w,h):
 return im.resize((w,h),Image.Resampling.LANCZOS)
def arr(im,mode):
 a=np.asarray(im,dtype=np.float32)
 if mode=='highpass':a=a-np.asarray(im.filter(ImageFilter.GaussianBlur(2.0)),dtype=np.float32)
 return a
def integral(T):
 return np.pad(T.astype(np.float64),[(1,0),(1,0)]).cumsum(0).cumsum(1)
def rect(roll,h,w):
 return roll[h:,w:]-roll[h:,:-w]-roll[:-h,w:]+roll[:-h,:-w]
def match(im,pic,ss,mode='gray'):
 T=arr(im,mode)
 rs=integral(T);sq=integral(T*T)
 W,H=pic.size
 opts=[]
 def attempt(w,h):
  if (w,h)in touched or w>im.width or h>im.height or min(w,h)<12:return
  touched.add((w,h))
  A=arr(resize(pic,w,h),mode)
  ac=A-A.mean(dtype=np.float64)
  dot=fftconvolve(T,ac[::-1,::-1],mode='valid')
  lv=np.maximum(rect(sq,h,w)-rect(rs,h,w)**2/(w*h),1e-6)
  z=dot/(np.sqrt(float((ac*ac).sum()))*np.sqrt(lv))
  y,x=np.unravel_index(int(np.argmax(z)),z.shape)
  peak=float(z[y,x])
  # One competitor from a center at least one template width or height away, same scale.
  v=z.copy(); v[max(0,y-h):y+h+1,max(0,x-w):x+w+1]=-np.inf
  if np.isfinite(v).any():
   yy,xx=np.unravel_index(int(np.argmax(v)),v.shape)
   runner=[int(xx),int(yy),round(float(v[yy,xx]),6)]
  else: runner=None
  opts.append((peak,int(x),int(y),w,h,runner))
 touched=set()
 for s in ss:attempt(round(W*s),round(H*s))
 for _,x,y,w,h,z in sorted(opts,reverse=True)[:3]:
  for dw in range(-4,5):
   for dh in range(-4,5):
    if abs((w+dw)/(h+dh)/(W/H)-1)<=.10:attempt(w+dw,h+dh)
 peak,x,y,w,h,alt=max(opts)
 return {'target':[im.width,im.height],'template':[W,H],
 'box':[x,y,x+w,y+h],'ncc':round(peak,6),'disjoint_same_scale':[x for x in alt] if alt else None,
 'searched_dim_combinations':len(touched)}
a,b=xref(151)[0],xref(152)[0]
sclose=np.arange(.35,2.51,.025)
sfolio=np.arange(.26,2.2,.028)
top11=Image.open(R/'f11top.jpg').convert('L')
crop11=Image.open(R/'f11body.jpg').convert('L')
crop17=Image.open(R/'f17top.jpg').convert('L')
assert crop11.size==(900,292) and crop17.size==(900,443) and top11.size==(900,287)
assert sha((R/'f11body.jpg').read_bytes())=='7cee8ea3b4e0a3f1832a3b60e79e73700f11692982302c23226635c296775136'
assert sha((R/'f17top.jpg').read_bytes())=='484532ce83ae7628d252d2779c5261e17aac14e4e5cb66ddb271214b6780b660'
C=xref(243)[0]
Z=xref(171)[0]
small=[('full',(0,0,a.width,a.height)),('interior',(8,8,a.width-8,a.height-8)),('ink_band',(10,12,a.width-7,a.height-9))]
out={'source_hashes':{x:sha((R/x).read_bytes())for x in ['paper.pdf','f11top.jpg','f11body.jpg','f17top.jpg']},
     'fig_xrefs':{i:xref(i)[1]for i in (39,90,91,128,151,152,171,242,243)},
     'author_62a_to_62b':{},'yale_f11v_body_native_xywh':[650,1880,2000,650], 'yale_f11v_empty_top_native_xywh':[0,0,2825,900],'yale_f17v_native_crop':[0,0,2843,1400],
     'folio_canvas_approx_crop_relation':{},'figure_87_calibration':{},'negative_on_other_folio':{}, 'f17v_check':{}}
for label,reg in small:
 for m in ['gray','highpass']:
  out['author_62a_to_62b'][label+'_'+m]=match(b,a.crop(reg),sclose,m)
for name,tp in [('62A',a),('62B',b),('shape_ORT',xref(90)[0]),('shape_AT',xref(91)[0])]:
 out['folio_canvas_approx_crop_relation'][name]=match(crop11,tp,sfolio,'gray')
 if name in {'62A','62B'}:
  out['figure_87_calibration'][name]=match(C,tp,sclose,'gray')
  out['negative_on_other_folio'][name]=match(crop17,tp,sfolio,'gray')
out['f17v_check']['72']=match(crop17,Z,sfolio,'gray')
# Descriptive region-wise comparison using the full-figure fit, with no resizing or offset retuned locally.
x0,y0,x1,y1=out['author_62a_to_62b']['full_gray']['box']
aa=np.asarray(resize(a,x1-x0,y1-y0),dtype=np.float64)
bb=np.asarray(b.crop((x0,y0,x1,y1)),dtype=np.float64)
out['fixed_aligned_subregion_ncc']={}
for k,x,y,X,Y in [('prefix_core',15,20,150,100),('right_suffix_region',157,66,200,120)]:
 u=aa[y:Y,x:X].ravel();v=bb[y:Y,x:X].ravel()
 out['fixed_aligned_subregion_ncc'][k]={'bbox_on_aligned_local':[x,y,X,Y], 'ncc':round(float(np.corrcoef(u,v)[0,1]),6)}
print(json.dumps(out,indent=2,sort_keys=True))

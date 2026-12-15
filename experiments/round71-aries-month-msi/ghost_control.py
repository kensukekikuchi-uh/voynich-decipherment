#!/usr/bin/env python3
"""Localize Davis's published author-provided known two-image comparison. Not a hidden-month classifier."""
from pathlib import Path
import argparse,json,math
from PIL import Image,ImageOps
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve

def openim(p):
 return ImageOps.exif_transpose(Image.open(p)).convert("RGB")
def signal(im,ch):
 a=np.asarray(im,dtype=np.float32)
 if ch=="g":q=a[:,:,1]
 elif ch=="r":q=a[:,:,0]
 elif ch=="blue-diff":q=a[:,:,2]-(a[:,:,0]+a[:,:,1])*.5
 else:q=a@np.array([.25,.55,.20], dtype=np.float32)
 return gaussian_filter(q,.8)-gaussian_filter(q,8.5)
def ncc(a,t):
 t=t-t.mean();one=np.ones_like(t);inv=max(np.linalg.norm(t),.005)
 def C(x, y):return fftconvolve(x,y[::-1,::-1],mode='valid')
 a1=C(a,one);a2=C(a*a,one)
 return C(a,t)/(np.sqrt(np.maximum(a2-a1*a1/t.size,.0001))*inv)
def search(source,where,template,flipped,ch,ratios):
 q=3
 if flipped:template=ImageOps.mirror(template)
 source=openim(source).crop(where)
 nw,nh=source.size
 f=signal(source.resize((round(nw/q),round(nh/q)),Image.Resampling.LANCZOS),ch)
 rows=[]
 for fac in ratios:
  for angle in (-3,0,3):
   scaled=template.resize(tuple(round(n*fac) for n in template.size),Image.Resampling.LANCZOS)
   scaled=scaled.rotate(angle,resample=Image.Resampling.BICUBIC)
   t=signal(scaled,ch)
   if any(x<y for x,y in zip(f.shape,t.shape)):continue
   h=ncc(f,t)
   idx=np.argmax(h)
   y,x=np.unravel_index(idx,h.shape)
   rows.append((float(h[y,x]),x,y,*scaled.size,float(fac),int(angle)))
 top=max(rows)
 other=sorted([t for t in rows if math.hypot(top[1]-t[1],top[2]-t[2])>=35],reverse=True)
 score,x,y,w,h,fac,angle=top
 x0,y0=where[:2]
 return {"bbox":[x0+x*q,y0+y*q,x0+(x+w)*q,y0+(y+h)*q],"ncc":score,"best_spatially_different_variant":None if not other else other[0], "scale_pre_q":fac,"angle":angle}
def main():
 p=argparse.ArgumentParser();p.add_argument('davis',type=Path);p.add_argument('recto',type=Path);p.add_argument('flu',type=Path)
 a=p.parse_args();d=openim(a.davis)
 # First slide has only photographed templates; exclude black slide background and right-hand printed labels.
 base=d.crop((198,150,650,297));ghost=d.crop((198,414,650,559))
 ms=openim(a.flu)
 result={"recto":search(a.recto,(3000,385,5375,1585),base,False,"luma",np.linspace(.23,.60,42)),
         "verso_mirror":search(a.flu,(1400,800,4700,2500),ghost,True,"luma",np.linspace(.35,.75,41))}
 print(json.dumps(result,indent=2,default=lambda x:x.item()))
if __name__=='__main__':main()

#!/usr/bin/env python3
from pathlib import Path
import argparse,json
from PIL import Image,ImageOps
from scipy.ndimage import gaussian_filter
import numpy as np
W,H=432,128
def load(path):
 return ImageOps.exif_transpose(Image.open(path)).convert('RGB')
def warp(im,box,mir):
 # Add search background beyond the original bounding box before any shift.
 x,y,xx,yy=box;marg=16
 sx=(xx-x)/W;sy=(yy-y)/H
 xx0=xx if mir else x
 m=-sx if mir else sx
 return np.array(im.transform((W+2*marg,H+2*marg),Image.Transform.AFFINE,
        (m,0,xx0-marg*m,0,sy,y-marg*sy),Image.Resampling.BICUBIC),dtype=np.float32)
def cropfeat(p,kind):
 r,g,b=np.moveaxis(p,-1,0)
 v={'dark_luma': -(.25*r+.55*g+.20*b),'dark_G':-g,'blue_minus_red':b-r}[kind]
 return gaussian_filter(v,1.2)-gaussian_filter(v,6.0)
def corr(x,y):
 x=x.ravel()-np.mean(x); y=y.ravel()-np.mean(y)
 return float(np.dot(x,y)/max(np.linalg.norm(x)*np.linalg.norm(y),1e-8))
def main():
 p=argparse.ArgumentParser()
 p.add_argument('recto',type=Path);p.add_argument('ms',type=Path);p.add_argument('ghost_json',type=Path)
 a=p.parse_args()
 rd=load(a.recto);vs=load(a.ms);j=json.loads(a.ghost_json.read_bytes())
 box0=j['recto']['bbox'];box1=j["verso_mirror"]['bbox']
 width=box1[2]-box1[0];height=box1[3]-box1[1]
 qa=warp(rd,box0,False)
 # Keep a margin for filters and fitted offset. Distinct columns, never use held x316–416 to choose offset.
 ys,xfit,yh,xhold=slice(16+10,16+112),slice(16+10,16+311),slice(16+10,16+112),slice(16+316,16+416)
 result={}
 for key,dx,dy,mirror in [('mirror',0,0,True),('nonmirror',0,0,False),('mirror-left',-width,0,True),
      ('mirror-right',width,0,True),('mirror-up',0,-height,True),('mirror-down',0,height,True)]:
  qb=warp(vs,[box1[0]+dx,box1[1]+dy,box1[2]+dx,box1[3]+dy],mirror)
  rows=[]
  for ch in ('dark_luma','dark_G','blue_minus_red'):
   xa=cropfeat(qa,'dark_luma');xb=cropfeat(qb,ch)
   best=max((corr(xa[ys,xfit],xb[ys.start+y:ys.stop+y,xfit.start+x:xfit.stop+x]),x,y)
       for y in range(-14,15) for x in range(-14,15))
   score,x,y=best
   hold=corr(xa[yh,xhold],xb[yh.start+y:yh.stop+y,xhold.start+x:xhold.stop+x])
   rows.append([ch,score,x,y,hold])
  result[key]=rows
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()

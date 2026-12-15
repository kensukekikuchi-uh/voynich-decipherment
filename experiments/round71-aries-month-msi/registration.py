#!/usr/bin/env python3
"""Fit same-folio Yale-to-MSI local affine on ring controls outside fixed Aries month boxes.
Produces JSON with held-outs before target windows. Requires numpy, scipy and Pillow."""
from pathlib import Path
from itertools import combinations
import argparse, hashlib, json, math
import numpy as np
from PIL import Image,ImageOps
from scipy.ndimage import gaussian_filter,map_coordinates
from scipy.signal import fftconvolve

CFG = {
"70": {"center": (1644,1670), "r":260, "off":(1733,1783), "target":(1610,1726,1826,1840),
       "controls":{"V": (1410,1230,1585,1306), "B1": (1758,1495,1864,1570),"B2": (1660,1820,1748,1875)}},
"71": {"center": (1280,1770), "r":299, "off":(1281,1903), "target":(1180,1842,1381,1963),
       "controls":{"V": (1198,2020,1411,2099), "B1": (1370,1570,1485,1670),"B2": (1240,1936,1320,1971)}}}
# Prior R5 scale sketch, also a neutral starting scale for a neighboring folio photographed on same stand.
SEED=np.array([[803,190],[1.864,.042],[-.038,1.850]])
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def coords(p,step=1):
    xx,yy=np.meshgrid(np.arange(p[0],p[2],step),np.arange(p[1],p[3],step))
    return np.stack((xx,yy))
def transform(xy,aff):
    flat=xy.reshape(2,-1).T
    ms=flat@aff[1:]+aff[:1]
    return ms.T.reshape(xy.shape)
def from_image(path,cap=2200):
    im=ImageOps.exif_transpose(Image.open(path)).convert('L')
    orig=im.size
    im.thumbnail((cap,cap),Image.Resampling.LANCZOS)
    arr=np.asarray(im,dtype=np.float32)
    return arr, np.array(im.size)/orig, orig

def sample(arr,scale,xy):
    return map_coordinates(arr, (xy*np.array(scale)[:,None,None])[::-1], order=1, mode='nearest')
def feature(im):
    q=255.-im
    return gaussian_filter(q,.7)-gaussian_filter(q,4.2)
def corr(S,T,w=None):
    if w is None:w=np.ones(T.shape,np.float32)
    count=w.sum()
    t=w*(T-(T*w).sum()/count)
    tnorm=np.linalg.norm(t)
    def C(A,B):return fftconvolve(A,B[::-1,::-1],mode='valid')
    denom=np.sqrt(np.clip(C(S*S,w)-C(S,w)**2/count,0.01,None))*max(tnorm,.001)
    return C(S,t)/denom

def phase(cfg,arr,sa,brr,sb,seed):
    # Large masked template under coarse scale/orientation variants. Do not correlate the inner medallion.
    cx,cy=cfg["center"];rad=cfg["r"]; half=3*rad; step=10; extra=390
    Txy=coords((cx-half,cy-half,cx+half+1,cy+half+1),step)
    Sxy=coords((cx-half-extra,cy-half-extra,cx+half+extra+1,cy+half+extra+1),step)
    T=feature(sample(arr,sa,Txy))
    mask=(np.sum((Txy-np.array([cx,cy])[:,None,None])**2,axis=0)>(1.12*rad)**2).astype(np.float32)
    candidates=[]
    for degree in (-3,0,3):
        a=degree*math.pi/180;R=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
        for fac in (.9,.95,1.,1.05,1.1):
            z=seed.copy();z[1:]=fac*(R@seed[1:])
            z[0]=np.array([1,cx,cy])@seed-np.array([cx,cy])@z[1:]
            S=feature(sample(brr,sb,transform(Sxy,z)))
            cc=corr(S,T,mask)
            j,i=np.unravel_index(int(np.argmax(cc)),cc.shape)
            z[0]+=np.array([step*i-extra,step*j-extra])@z[1:]
            candidates.append((float(cc[j,i]),fac,degree,int(i),int(j),z))
    b=max(candidates,key=lambda row:row[0])
    return b[5],b[:5]

def genpts(cfg):
    for ri,mul in enumerate((1.26,1.75,2.27)):
        for j in range(16):
            a=(j+.22)*math.tau/16
            x,y=np.round(np.array(cfg['center'])+cfg['r']*mul*np.array([math.cos(a),math.sin(a)])).astype(int)
            if (x-cfg['off'][0])**2+(y-cfg['off'][1])**2<197**2:continue
            yield ri,j,int(x),int(y),(j%4==3)
def findpts(cfg,arr,sa,brr,sb,z,d):
    rows=[]
    for ri,j,x,y,held in genpts(cfg):
        step=4; half=52
        Sxy=coords((x-half-d,y-half-d,x+half+d+1,y+half+d+1),step)
        Txy=coords((x-half,y-half,x+half+1,y+half+1),step)
        Tl=sample(arr,sa,Sxy)
        T=feature(Tl)[d//step:-d//step,d//step:-d//step]
        S=feature(sample(brr,sb,transform(Sxy,z)))
        q=corr(S,T)
        row,col=np.unravel_index(int(np.argmax(q)),q.shape)
        near=np.sum((np.indices(q.shape)-np.array([row,col])[:,None,None])**2,axis=0)>9
        strongest=float(q[row,col]);margin=strongest-float(q[near].max())
        def quad(seq,i):
            if not 0<i<len(seq)-1:return 0.
            u,v,w=map(float,seq[i-1:i+2]);k=u-2*v+w
            return max(-.5,min(.5,.5*(u-w)/k)) if k<-.002 else 0.
        xx=x+(col+quad(q[row,:],col))*step-d; yy=y+(row+quad(q[:,col],row))*step-d
        xy=np.array([1,xx,yy])@z
        keep=bool(strongest>=.44 and margin>=.065 and np.std(T)>1.7 and 0<row<q.shape[0]-1 and 0<col<q.shape[1]-1)
        rows.append([ri,j,x,y,*map(float,xy),strongest,margin,float(np.std(T)),held,keep])
    return rows
def train(rows,z,max_err):
    train=[t for t in rows if t[-1] and not t[-2]]
    x=np.array([[1,r[2],r[3]] for r in train]);y=np.array([r[4:6] for r in train]);inv=np.linalg.inv(z[1:])
    def fit(sel):return np.linalg.lstsq(x[sel],y[sel],rcond=None)[0]
    def dist(m):return np.linalg.norm((x@m-y)@inv,axis=1)
    if len(train)<6:raise ValueError('not enough uniquely correlated train patches')
    win=None
    for ii in combinations(range(len(x)),3):
        sel=list(ii)
        if abs(np.linalg.det(x[sel]))<15000:continue
        m=fit(sel);dd=dist(m);sel2=np.flatnonzero(dd<=max_err)
        score=(len(sel2),-float(np.median(np.minimum(dd,10*max_err))))
        if win is None or score>win[0]:win=(score,sel2)
    if win is None or len(win[1])<6:raise ValueError("fewer than six distributed training inliers")
    m=fit(win[1])
    return m, [train[i][0:2] for i in win[1]]
def main():
    p=argparse.ArgumentParser()
    p.add_argument('folio',choices=CFG)
    p.add_argument('yale',type=Path);p.add_argument('ms',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--skip-phase',action='store_true')
    p.add_argument('--relative-seed',action='store_true')
    p.add_argument('--reverse-contrast',action='store_true')
    args=p.parse_args()
    cfg=CFG[args.folio]; A,sa,ysz=from_image(args.yale); B,sb,msz=from_image(args.ms)
    seed=np.array([[0.,0.],[msz[0]/ysz[0],0.],[0.,msz[1]/ysz[1]]]) if args.relative_seed else SEED
    if args.reverse_contrast: B=255.-B
    z,cs=(seed,None) if args.skip_phase else phase(cfg,A,sa,B,sb,seed)
    rows=findpts(cfg,A,sa,B,sb,z,d=36)
    m,chosen=train(rows,z,12)
    fine=findpts(cfg,A,sa,B,sb,m,d=24)
    m2,chosen2=train(fine,m,8)
    inv=np.linalg.inv(m2[1:])
    fits=[]
    for row in fine:
        q=np.array([1,row[2],row[3]])@m2-np.array(row[4:6])
        fits.append([*row,float(np.linalg.norm(q@inv))])
    used=[row[-1] for row in fits if row[0:2] in chosen2]
    held=[row[-1] for row in fits if row[-2] and row[-3]]
    json.dump({'folio':args.folio,'yale_sha':sha(args.yale),'ms_sha':sha(args.ms),'yale_xy':ysz,'ms_xyp':msz,
         'affine_block_order': '[constant, X, Y] -> [MSI natural top-left X, Y], after exif',
         'initial_coarse_match':cs,'initial_affine':z.tolist(),
         'phase1_inlier_keys':chosen,'final_affine':m2.tolist(),
         'phase2_inlier_keys':chosen2,'yale_train_errors':used,'yale_held_errors':held,
         'fit_rows_schema':['radius_index','angle_index','x','y','ms_x','ms_y','ncc','uniqueness_margin','feature_std','held_out','quality','err_yale_px'],
         'phase2_all':fits}, args.out.open('w'),indent=2)
    print(args.ms.name,msz,cs,len(used),np.median(used),len(held),np.median(held),round(max(held,default=999),1))

if __name__=='__main__':main()

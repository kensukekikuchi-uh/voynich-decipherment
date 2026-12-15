#!/usr/bin/env python3
"""MS 408 fol. 116r/v: detect mirror-image show-through; no inferences on erased text.
Estimated from published images, diagnostic not laboratory MSI spectroscopy. Initial placement
and grids were selected after visual and computational exploration; the leave-out is internal only.
"""
import anchor as A
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,uniform_filter,map_coordinates
from scipy.signal import fftconvolve
from scipy.optimize import least_squares
import json
D=A.D
def im(n):
    return np.asarray(Image.open(D/(str(n)+'.jpg')))[:,:,1].astype('float32')
def hi(a):
    high=gaussian_filter(a,1.4)-gaussian_filter(a,6)
    return np.clip(high/np.sqrt(1+uniform_filter(high*high,23)), -2.5,2.5)
def ccmap(A,B):
    # normalized correlation target A vs each local window of B, even lengths
    t=A-A.mean()
    sy,sx=t.shape
    num=fftconvolve(B,t[::-1,::-1],mode='valid')
    den=np.sqrt(np.maximum(1e-6,uniform_filter(B*B,t.shape)-uniform_filter(B,t.shape)**2)[sy//2:-sy//2+1,sx//2:-sx//2+1]*t.size*(t*t).sum())
    return num/den
def poly(x,y):
    X=(x-1200)/1000;Y=(y-700)/1000
    return np.stack([X*0+1,X,Y,X*Y,X**2,Y**2],axis=-1)
def score(scan,ref,flip):
    v=im(scan);r=im(ref)
    if flip:r=np.fliplr(r)
    V=hi(v);R=hi(r);msi=scan=='d116'
    if msi:
        xx=range(326,1855,191);yy=range(102,643,180)
        dx,dy,h,m=-248,-154,67,93
    else:
        xx=range(850,2171,220);yy=range(420,3061,220)
        dx,dy,h,m=128,34,90,86
    train=[];test=[]
    for j,y in enumerate(yy):
        for i,x in enumerate(xx):
            if (i+j)%2:test.append((x,y));continue
            t=V[y-h:y+h,x-h:x+h];w=h+m
            cc=ccmap(t,R[y-dy-w:y-dy+w,x-dx-w:x-dx+w])
            iy,ix=np.unravel_index(cc.argmax(),cc.shape)
            train.append([x,y,dx+m-ix,dy+m-iy,float(cc.max())])
    X,Y,A,B,C=np.transpose(train);K=poly(X,Y)
    params=np.array([least_squares(lambda b:K@b-z,np.linalg.lstsq(K,z,rcond=None)[0],loss='soft_l1',f_scale=2.).x for z in (A,B)]).T
    out=[]
    for x,y in test:
        yy_,xx_=np.mgrid[y-h:y+h,x-h:x+h]
        est=poly(xx_,yy_)@params
        u=xx_-np.clip(est[:,:,0],dx-m,dx+m);t=yy_-np.clip(est[:,:,1],dy-m,dy+m)
        box=V[y-h:y+h,x-h:x+h]
        pred=map_coordinates(R,(t,u),order=1)
        rg=map_coordinates(r,(t,u),order=1)
        # Also ask about dark ink beds. A mild high-pass is used to avoid comparing
        # shadings across different edges. Same mask displaced in each direction as control.
        ink=(rg<115)&(pred<-.6)
        ink[:15,:]=False;ink[-15:,:]=False;ink[:,:15]=False;ink[:,-15:]=False
        diff=(np.roll(box,14,0)+np.roll(box,-14,0)+np.roll(box,14,1)+np.roll(box,-14,1))*.25-box
        out.append(dict(x=x,y=y,ncc=round(float(np.corrcoef(pred.ravel(),box.ravel())[0,1]),5),
             n_ink=int(ink.sum()),relative_darkness=round(float(diff[ink].mean()),5) if ink.sum()>50 else None))
    ds=[v['relative_darkness'] for v in out if v['relative_darkness'] is not None]
    return dict(train=len(train),check=len(test),median_train_peak=round(float(np.median(C)),5),median_check_ncc=round(float(np.median([v['ncc'] for v in out])),5),
      ncc_over_0_05=sum(v['ncc']>.05 for v in out),n_darker=sum(x>0 for x in ds),of_n=len(ds),
      median_relative_darkness=round(float(np.median(ds)),5),params=params.round(6).tolist(),patches=out)
if __name__=='__main__':
    u={k:A.URLS[k] for k in ['1006277.jpg','1006276.jpg','d116.jpg','1006256.jpg']}
    for n in [1006274,1006275]:
        u[f'{n}.jpg']=f'https://collections.library.yale.edu/iiif/2/{n}/full/full/0/default.jpg'
    report={'files':A.files(u),'tests':{}}
    for scan in (1006277,'d116'):
        for src,flip in ((1006276,True),(1006276,False),(1006274,True),(1006275,False),(1006256,True)):
            key=f'{scan}:{src}:flip{int(flip)}'
            res=score(scan,src,flip)
            report['tests'][key]=res
            print(key,{k:v for k,v in res.items() if k not in ['params','patches']},flush=True)
    (A.HERE/'register.json').write_text(json.dumps(report,indent=2)+'\n')


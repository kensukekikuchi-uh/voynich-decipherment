#!/usr/bin/env python3
"""Fixed-point verification and local spatial sensitivity. Does not reuse the original alignment search or re-fit hold-out."""
import csv,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
cache,pkg=map(Path,sys.argv[1:3])
with (pkg/'sources.tsv').open() as f:src=dict((r['filename'],r['sha256']) for r in csv.DictReader(f,delimiter='\t'))
def load(name):
    p=cache/name;assert hashlib.sha256(p.read_bytes()).hexdigest()==src[name],p
    return np.asarray(Image.open(p).convert('RGB'),dtype=np.int16)
def bilinear(im, x,y):
    i=np.floor(x).astype('int64');j=np.floor(y).astype('int64')
    wx=x-i;wy=y-j
    return (im[j[:,None],i[None,:]]*(1-wy)[:,None]*(1-wx)[None,:]
        +im[j[:,None]+1,i[None,:]]*wy[:,None]*(1-wx)[None,:]
        +im[j[:,None],i[None,:]+1]*(1-wy)[:,None]*wx[None,:]
        +im[j[:,None]+1,i[None,:]+1]*wy[:,None]*wx[None,:])
def corr(u,v):
    a=u.astype('float64').ravel().copy();b=v.astype('float64').ravel().copy()
    a-=a.mean();b-=b.mean()
    return float(np.dot(a,b)/math.sqrt(np.dot(a,a)*np.dot(b,b)))
def cc(a):
    # Enumerate connected 8-neighbour components independently, without image labeling routines.
    openpix=set(map(tuple,np.argwhere(a)))
    counts=[]
    while openpix:
        stack=[openpix.pop()];n=0
        while stack:
            y,x=stack.pop();n+=1
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    q=y+dy,x+dx
                    if q in openpix:
                        openpix.remove(q);stack.append(q)
        counts.append(n)
    return a.size,int(a.sum()),sorted((n for n in counts if n>=6),reverse=True)
a=load('f13r.jpg')
green={}
for name,(x0,y0,x1,y1) in {'raw':(0,894,79,1415),'core':(97,894,166,1415),'expanded':(88,894,176,1415),
                           'own':(184,946,257,1433),'own_left12':(172,946,245,1433),'own_right12':(196,946,269,1433)}.items():
    r,g,b=a[y0:y1,x0:x1].transpose((2,0,1))
    green[name]={str(dr)+':'+str(db):cc((g-r>=dr)&(g-b>=db)) for dr,db in ((5,8),(15,18),(0,0))}
def read_align():
    rec=[]
    for l in (pkg/'measure.tsv').read_text().splitlines():
        q=l.split('\t')
        if len(q)==8 and q[0] in ('f11v','f13v','f73v','f75v','f58v'):
            rec.append((q[0],*map(float,q[1:])))
    assert len(rec)==5
    return rec
source_raw=(a[:,:,0]-a[:,:,1]).astype(np.float64)
source_smooth=gaussian_filter(source_raw,2.2)
ret={}
for f,tr,ho,x,y,sx,sy,h in read_align():
    b=load(f+'.jpg');z0=(b[:,:,0]-b[:,:,1]).astype(np.float64);z1=gaussian_filter(z0,2.2)
    def s_crop(img1,img2,row,mask=None):
        ys=row+3*np.arange((1413-row)//3,dtype=np.float64);xs=3*np.arange(23,dtype=np.float64)
        # Use the training transform exactly, no fitting to any of these targets.
        u=img1[ys.astype(int)[:,None],xs.astype(int)[None,:]]
        v=bilinear(img2,x+xs*sx,y+(ys-935)*sy)
        if mask=='demean_row':
            u=u-u.mean(axis=1,keepdims=True);v=v-v.mean(axis=1,keepdims=True)
        if mask=='demean_col':
            u=u-u.mean(axis=0,keepdims=True);v=v-v.mean(axis=0,keepdims=True)
        return [int(u.size),round(corr(u,v),8)]
    target=s_crop(source_smooth,z1,1275)
    assert abs(target[1]-ho)<8e-7, (f,target,ho)
    # Additional guard for convolution overlap plus one residual check controlling vertical row profile.
    ret[f]={'ncc_original_hold_like':target,
            'ncc_raw_rgb_RminusG_guard_y1290':s_crop(source_raw,z0,1290),
            'ncc_smooth_guard_y1290':s_crop(source_smooth,z1,1290),
            'ncc_smooth_guard_rowmean_removed_y1290':s_crop(source_smooth,z1,1290,'demean_row'),
            'ncc_smooth_guard_colmean_removed_y1290':s_crop(source_smooth,z1,1290,'demean_col'),
            'integer_grid_slots_winner_train_size':(1+int(68*sx//3))*(1+int(326*sy//3))}
u=Image.fromarray(a.astype('uint8')).resize((1397,2000),Image.Resampling.LANCZOS)
k=load('author-f13-enh.png').astype('float64')
v=np.asarray(u,dtype='float64')
assert k.shape==v.shape
r=np.array([.299,.587,.114])
X=np.s_[480:760,0:42]
orig=[int(v[X].shape[0]*v[X].shape[1]),
      round(corr((v[:,:,0]-v[:,:,1])[X],(k[:,:,0]-k[:,:,1])[X]),6),
      round(corr((v@r)[X],(k@r)[X]),6)]
assert orig==[11760,0.981653,0.974894],orig
print(json.dumps({'author_png_fraction':orig,'rgb_component_recount':green,'holdout':ret},indent=2))


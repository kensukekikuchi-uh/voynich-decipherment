"""Supplementary noise check after the raw threshold also detected parchment grain.
No automatic identifications: each detection is merely an ink-like connected blob.
"""
from layout import *
from sources import path
from PIL import Image
from scipy.ndimage import gaussian_filter,label, find_objects
import numpy as np
def blobs(n,x0,yt,yb):
    im=Image.open(path(str(n)+'-full.jpg')).convert('L').crop((x0-620,yt-45,x0+620,yb+45))
    a=np.asarray(im,dtype='f')
    diff=gaussian_filter(a,11)-gaussian_filter(a,1.8)
    out={}
    for threshold in (10,15,20,25,30):
        mask=diff>threshold
        lab,nc=label(mask,np.ones((3,3),dtype='u1'));sizes=np.bincount(lab.ravel())
        regions=[]
        for i,(ys,xs) in enumerate(find_objects(lab),start=1):
            if sizes[i]<40 or xs.stop-xs.start<7 or ys.stop-ys.start<6:continue
            if not 45<=(ys.start+ys.stop)/2<diff.shape[0]-45:continue
            if xs.stop<70 or xs.start>1170:continue
            regions.append((xs.start-620,xs.stop-620))
        ll=[max(-b,0) for a,b in regions if a<0];rr=[max(0,a) for a,b in regions if b>0]
        out[threshold]=[min(ll) if ll else None,min(rr) if rr else None]
    return out
if __name__=='__main__':
    a=json.loads((BASE/'ink.json').read_text())['independent_pixel_check']
    for k,b in a.items():
        for r in b['rows']:
            r['filtered_left_right_nearest_px']=blobs(b['yale'],b['x'],*r['region'])
            print(k,r['region'],r['filtered_left_right_nearest_px'])
    save('diagnostic.json',a)

#!/usr/bin/env python3
"""Post-hoc location sensitivity: mask interpolation precedes high-pass."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.signal import correlate2d

y,t=map(Path,sys.argv[1:3])
assert hashlib.sha256(y.read_bytes()).hexdigest()=="d02e73e9d81daa461d39beda0340b2acccadcd9db898605fc00b4f126e3e60bf"
assert hashlib.sha256(t.read_bytes()).hexdigest()=="89a0123269ef82437569700f7a99a1a2e543805dce8741b017557b88c594ea41"
sample=np.asarray(Image.open(t).convert("L"),dtype=float)[26:30,17:93].copy()
j0,k0,j1,k1=(395,385,2870,1005)
full=Image.open(y).convert("L").crop((j0,k0,j1,k1))
out={}
for hw in (3,5,7,10):
    first,last=38-hw,39+hw
    temp=sample.copy()
    for i in range(4):
        temp[i,first:last]=np.interp(np.arange(first,last),[first-1,last],
                                    [temp[i,first-1],temp[i,last]])
    weights=np.ones_like(temp)
    weights[:,first:last]=0
    target=temp-gaussian_filter(temp,(0.2,2.0))
    target=(target-target[weights>0].mean())*weights
    best=None
    for sw in range(91,132):
        for sh in range(19,43):
            a=np.asarray(full.resize((sw,sh),Image.Resampling.LANCZOS),dtype=float)
            a=a-gaussian_filter(a,(0.2,2.0))
            mean=correlate2d(a,weights,mode="valid")
            den=correlate2d(a*a,weights,mode="valid")-mean*mean/weights.sum()
            num=correlate2d(a,target,mode="valid")
            score=num/np.sqrt(np.maximum(den,1e-8)*(target*target).sum())
            iy,ix=map(int,np.unravel_index(score.argmax(),score.shape))
            rx=round(j0+(ix+38.5)*(j1-j0)/sw)
            ry=round(k0+iy*(k1-k0)/sh)
            stat=(float(score[iy,ix]),rx,ry,sw,sh,ix,iy)
            if best is None or stat>best:
                best=stat
    out[str(last-first)]={"peak_score":round(best[0],6),"x_raw_approximate":best[1],
                           "y_patch_raw_approximate":best[2],"resized_yale_wh":list(best[3:5])}
print(json.dumps({"red_mask_width_thumb_px":out,
                  "status":"post_hoc_location_sensitivity_not_an_independent_decoding"},
                  indent=2,sort_keys=True))

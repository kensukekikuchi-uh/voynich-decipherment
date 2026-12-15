#!/usr/bin/env python3
"""Post-hoc image matching for locating author figures, not measuring plaintext.
Requires Pillow, NumPy, SciPy. python3 align.py YALE_JPG FIGURE_008_JPG PAGE13_THUMB_JPG
File URLs and SHA-256 in sources.tsv; all boxes are Pillow xyxy, 0-origin.
Scores are zero-mean high-pass normalized correlations, not probabilities.
"""
from pathlib import Path
import sys
import hashlib
import json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve

def zz(im, sigma):
    a = np.asarray(im, dtype=float)
    return a - gaussian_filter(a, sigma)

def val(a, b, k):
    b = (b - b[k != 0].mean()) * k
    z = k[::-1, ::-1]
    ss = fftconvolve(a*a, z, "valid") - fftconvolve(a, z, "valid")**2/k.sum()
    return fftconvolve(a, b[::-1, ::-1], "valid") / np.sqrt(np.maximum(ss,1e-8)*(b*b).sum())

def oct5(yale, old):
    patch = old.convert("L").crop((996,845,1410,1018))
    a = zz(yale.convert("L").crop((405,411,2530,829)), 3.5)
    win, other = [], []
    for w in range(150,300,3):
        for ratio in (0.94, 1, 1.06):
            h = round(w*patch.height/patch.width*ratio)
            b = zz(patch.resize((w,h)), 3.5)
            rr = val(a,b,np.ones(b.shape))
            y, x = (int(v) for v in np.unravel_index(rr.argmax(),rr.shape))
            win.append((float(rr[y,x]),x+405,y+411,w,h))
            mask = np.zeros_like(rr,dtype=bool)
            mask[max(0,y-h//2):y+h//2, max(0,x-w//2):x+w//2] = True
            zz2 = np.where(mask,-1.,rr)
            y2,x2 = (int(v) for v in np.unravel_index(zz2.argmax(),zz2.shape))
            other.append((float(zz2[y2,x2]),x2+405,y2+411,w,h))
    return {"largest_score_xywh": max(win), "largest_outside_each_grid_winner_proximity": max(other)}

def oct24(yale, new):
    sample = np.asarray(new.convert("RGB"),dtype=float)[26:30,17:93]
    assert sample.shape == (4,76,3)
    z = yale.convert("RGB").crop((395,385,2870,905))
    out = {}
    for ch in range(3):
        k = np.ones(sample.shape[:2])
        k[:,36:43] = 0 # remove saturated annotation and neighboring JPEG artifacts
        b = zz(sample[:,:,ch], (0.2,2))
        global_results = []
        outside_results = []
        for sw in range(91,132):
            win_x = 395+(np.arange(sw-76+1)+38.5)*2475/sw
            for sh in range(16,36):
                win_y = 385+np.arange(sh-4+1)*520/sh
                a = zz(np.asarray(z.resize((sw,sh),Image.Resampling.LANCZOS),dtype=float)[:,:,ch], (.2,2))
                scores = val(a,b,k)
                def result(q):
                    iy,ix = (int(v) for v in np.unravel_index(q.argmax(),q.shape))
                    return (float(q[iy,ix]),round(win_x[ix]),round(win_y[iy]),sw,sh,ix,iy)
                global_results.append(result(scores))
                local = ((win_x>=1337)&(win_x<=1555))[None,:] & ((win_y>=620)&(win_y<=708))[:,None]
                outside_results.append(result(np.where(local, -1., scores)))
        out[str(ch)] = {
           "score_tick_x_raw_patch_y_resize_w_h_x_y": max(global_results),
           "top5": sorted(global_results,reverse=True)[:5],
           "best_outside_location_neighborhood": max(outside_results)
        }
    return out

def main():
    expect = (
        "d02e73e9d81daa461d39beda0340b2acccadcd9db898605fc00b4f126e3e60bf",
        "dd5375adcb3e6e92471cf4f903dababeadde30fc1a065db10adc917073fe1f8c",
        "89a0123269ef82437569700f7a99a1a2e543805dce8741b017557b88c594ea41",
    )
    args=[Path(p) for p in sys.argv[1:]]
    if len(args)!=3 or tuple(hashlib.sha256(p.read_bytes()).hexdigest() for p in args)!=expect:
        raise ValueError("supply fixed source images; hash mismatch")
    yale, a, b = (Image.open(p) for p in args)
    print(json.dumps({"oct5": oct5(yale,a), "oct24_small_raster": oct24(yale,b)},indent=2))
if __name__=="__main__":
    main()

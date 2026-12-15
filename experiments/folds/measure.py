"""Approximate optical strip widths from five transverse bands. Not a weave or binding analysis."""
from layout import *
from sources import path
from PIL import Image
import numpy as np
from statistics import median
# Physical features sought, from the reduced images. Dark outer background
# is detected at the edge gradient; the broad crease shadow near a local minimum.
SEARCH={
94:[(160,'min'),(2510,'min'),(4860,'edge')],
95:[(155,'edge'),(2510,'min'),(4870,'min')],
96:[(230,'min'),(2450,'min'),(4500,'min'),(6490,'min'),(7775,'edge')],
97:[(220,'edge'),(1585,'min'),(3540,'min'),(5620,'min'),(7960,'min')]}
BANDS=(.17,.35,.52,.69,.83)
def readscan(n):
    im=np.asarray(Image.open(path('10061'+str(n)+'-full.jpg')).convert('L'))
    H,W=im.shape;lines=[]
    for f in BANDS:
        ave=im[int((f-.071)*H):int((f+.071)*H)].mean(0)
        smoothed=np.convolve(ave,np.ones(13)/13,mode='same')
        features=[]
        for x,how in SEARCH[n]:
            a=max(28,x-145);b=min(W-28,x+145)
            if how=='edge':v=np.abs(smoothed[a-20:b-20]-smoothed[a+20:b+20]).argmax()
            else:v=smoothed[a:b].argmin()
            features.append(int(a+v))
        lines.append(features)
    sheetheight=[]
    for x in np.linspace(.12,.89,6):
        v=im[:,int((x-.042)*W):int((x+.042)*W)].mean(1)
        y=np.nonzero(v>132)[0]
        sheetheight.append(int(y[-1]-y[0]))
    y=median(sheetheight)
    boundaries=[median(s) for s in zip(*lines)]
    widths=[b-a for a,b in zip(boundaries,boundaries[1:])]
    if n in [94,97]:widths.reverse()
    return dict(boundaries_each_band=lines,median_boundaries=boundaries,sheet_height_median=y,
                widths_in_A_order=widths,relative_widths=[round(w/y,6) for w in widths])
def cross(widths):
    def row(part):
        x=[0]
        for j,i in enumerate(part):x.append(x[-1]+(-1)**j*widths[i])
        return x
    out={}
    for hinge,key in HINGES.items():
        coords=[row(ix) for ix in split(hinge,0)]
        excess=max(0,-min(min(xs) for xs in coords))/median(widths[:5])
        out[key]=dict(stations=[[round(v,5) for v in xs] for xs in coords],
                    crosses_fraction=round(excess,6),
                    fits_at_0_2_5_pct=[excess<=t+1e-9 for t in (0,.02,.05)])
    return out
def run():
    scans={n:readscan(n) for n in SEARCH}
    cond={}
    for n,m in product((94,95),(96,97)):
        cond[str(n)+'+'+str(m)]=cross(scans[n]['relative_widths']+scans[m]['relative_widths'])
    avg=lambda j,k:[(a+b)/2 for a,b in zip(scans[j]['relative_widths'],scans[k]['relative_widths'])]
    widths=avg(94,95)+avg(96,97)
    cond['paired_mean']=cross(widths)
    save('widths.json',dict(scans=scans,band_y=BANDS,mean_widths_per_height=widths,
        models=cond,caution='No-spine-overrun is only a necessary condition; the crease minima include lighting effects.'))
    print('widths',widths)
    for v,r in cond.items():print(v,{name:t['crosses_fraction'] for name,t in r.items()})
if __name__=='__main__':run()

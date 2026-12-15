#!/usr/bin/env python3
"""Illustrate a repeated-shape objection to Cheshire fig.58; NOT a trained classifier.
Boxes chosen visually after reading the hypothesis; repeat on two views of the same writing.
"""
import anchor as A
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
import numpy as np
import itertools,json
# index a=meriton final, b=o'pasaban final, c=mapeos final; letters are labels not readings.
boxes={'1006277.jpg':[(865,387,902,418),(1100,354,1127,398),(1362,339,1389,379)],
       'd116.jpg':[(529,220,568,249),(757,197,786,238),(1007,194,1035,232)]}
def crop(a,box,pad,nominal):
    x,y,u,v=box
    if nominal:
        x,y,u,v=(u+x)/2-18,(v+y)/2-24,(u+x)/2+18,(v+y)/2+24
    yy,xx=np.meshgrid(np.linspace(y-pad,v+pad,56),np.linspace(x-pad,u+pad,48),indexing='ij')
    p=map_coordinates(a,(yy,xx),order=1)
    return gaussian_filter(p,1.4)
def score(a,b):
    # match to within ~2 raw pixels; no rotation, affine or deformable optimization
    t=a[4:-4,4:-4].flatten()
    return round(max(float(np.corrcoef(t,b[4+j:52+j,4+i:44+i].flatten())[0,1]) for i,j in itertools.product(range(-3,4),repeat=2)),5)
def study(fn):
    a=np.asarray(Image.open(A.D/fn)).astype(float)
    out=[]
    for c,p,n in itertools.product([0,1],[2,5],[False,True]):
        parts=[crop(a[:,:,c],box,p,n) for box in boxes[fn]]
        vals={m:score(parts[i],parts[j]) for (i,j),m in zip([(0,1),(1,2),(0,2)],['ab','bc','ac'])}
        out.append(dict(channel=c,pad=p,fixed_size=n,match=vals))
    return out
if __name__=='__main__':
    files=A.files({f:A.URLS[f] for f in boxes})
    r={'files':files,'boxes':boxes,'records':{f:study(f) for f in boxes}}
    (A.HERE/'glyph.json').write_text(json.dumps(r,indent=2)+'\n')
    for k,data in r['records'].items():
        print(k, sum(x['match']['bc']>max(x['match']['ab'],x['match']['ac']) for x in data))
        print({c:np.round([min(y),np.median(y),max(y)],3).tolist() for c in ['ab','bc','ac'] for y in [[x['match'][c] for x in data]]})


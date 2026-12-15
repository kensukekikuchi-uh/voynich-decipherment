#!/usr/bin/env python3
"""Simple texture-ignoring silhouette sensitivity after word isolation. No ID claims."""
from pathlib import Path
from PIL import Image
import sys,io,fitz
import numpy as np

src=Path(sys.argv[1]); doc=fitz.open(src/"jansen.pdf")
assert doc[24].get_image_info(xrefs=True)[0]["xref"]==1011
paper=Image.open(io.BytesIO(doc.extract_image(1011)["image"])).convert("L")
boxes={
    "f39v.13":(30,27,231,100),
    "f55v.6":(34,23,210,101),
    "f2r.7":(36,15,223,113),
    "f47r.11":(38,17,243,133),
}
def normalized(im, threshold):
    # suppress isolated speckle; crop to required ink extent only after binarization.
    from scipy import ndimage as ndi
    mask=np.array(im,dtype=float)<threshold
    labs,n=ndi.label(mask,structure=np.ones((3,3)))
    area=np.bincount(labs.ravel()); area[0]=0
    mask=area[labs]>=max(2,round(mask.sum()*.012))
    yy,xx=np.where(mask)
    exact=Image.fromarray((mask[yy.min():yy.max()+1,xx.min():xx.max()+1]*255).astype('uint8'))
    out=np.zeros((58,118),dtype=bool)
    out[6:52,6:112]=np.asarray(exact.resize((106,46),Image.Resampling.BILINEAR))>=128
    return out
def score(a,b):
    return max(np.count_nonzero(a & (s:=np.roll(b,(y,x),(0,1))))/np.count_nonzero(a|s)
               for y in range(-4,5) for x in range(-4,5))

thresholds=(95,115,135,145,150,160,170,180,190)
print("source\t" + "\t".join("paper"+str(a)+"_candidate"+str(b) for a in (100,140) for b in thresholds))
for name,coords in boxes.items():
    candidate=Image.open(src/("check-"+name+".jpg")).crop(coords).convert("L")
    scores=[]
    for a in 100,140:
        am=normalized(paper,a); assert score(am,am)==1
        for b in thresholds:
            scores.append(score(am,normalized(candidate,b)))
    print(name,"\t".join(f"{x:.4f}" for x in scores),sep="\t")

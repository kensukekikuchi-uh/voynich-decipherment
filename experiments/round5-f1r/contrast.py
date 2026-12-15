"""Local image discrimination, not a transcription or physical unmixing of ink.
python contrast.py FOLDER OUTPUT
"""
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter,median_filter
import json,sys
import numpy as np
src,out=map(Path,sys.argv[1:]); out.mkdir(exist_ok=True)
# Positions in f1-reader strips (x); absolute y. User-selected on UV15, not held-out decipherments.
pos=[(94,1846),(128,1819),(147,1838),(114,2014),(122,1977),(140,2026),(104,2219),(118,2190)]
neg=[(69,1846),(128,1792),(160,1859),(95,1995),(150,1980),(138,2000),(81,2214),(135,2203),
     (41,2955),(118,3034),(85,3070),(335,1977),(350,2170),(320,1840)]
checks={'L-d':([(126,2318),(92,2405),(113,2373)],[(97,2323),(71,2405),(144,2370)]),
 'L-e':([(131,2547),(102,2584),(118,2605)],[(148,2558),(123,2584),(94,2610)]),
 'R-a':([(508,1610),(537,1590),(554,1629)],[(488,1613),(551,1570),(580,1640)]),
 'R-d':([(464,2127),(428,2180),(454,2181)],[(435,2127),(413,2160),(438,2170)])}
def get(k):
 a=Image.open(src/f'ma-UV{k}.tif').transpose(Image.Transpose.ROTATE_270)
 assert a.size==(6132,8176)
 z=np.asarray(a.crop((3810,1110,4665,5990))).astype('float32')
 z=median_filter(z, size=3)
 sm=gaussian_filter(z,sigma=3)
 # Gaussian background in narrow writing, avoid contrast rescaling/locally unstable ratios around holes.
 r=gaussian_filter(z,sigma=44)-sm
 return r[90:-90,90:-90]
f=np.dstack([get(7),get(15)]).astype(float)
def pix(points):
 return np.vstack([f[y-1200-4:y-1200+5,x-4:x+5].reshape(-1,2) for x,y in points])
p,n=pix(pos),pix(neg)
c=(np.cov(p.T)+np.cov(n.T))*.5
w=np.linalg.solve(c+0.05*np.mean(np.diag(c))*np.eye(2),p.mean(0)-n.mean(0))
w=w/((p.mean(0)-n.mean(0))@w)
base=[np.eye(2)[i]/(p.mean(0)-n.mean(0))[i] for i in [0,1]]
rows={}
for k,t in zip(['reflected-7','fluorescent-15','paired'],base+[w]):
 img=(f-n.mean(0))@t
 m=Image.fromarray(np.uint8(np.clip(226-img*199,0,255)))
 m.save(out/(k+'.png'))
 rows[k]={'weights':t.tolist(), 'trainpos':float(p.mean(0)@t),'trainneg':float(n.mean(0)@t),
   'selected_diagnostic_mean_gap':{g:float((pix(y).mean(0)-pix(z).mean(0))@t) for g,(y,z) in checks.items()},
   'leaf_control_q95':float(np.quantile(img[1700:1900,45:146],.95)),
   'leaf_control_q50':float(np.quantile(img[1700:1900,45:146],.5))}
print(json.dumps(rows,indent=2))


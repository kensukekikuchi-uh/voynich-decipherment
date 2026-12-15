import json
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import label
P=Path(__file__).resolve().parent
im=np.asarray(Image.open(P/'inputs/chantilly-f11r-locus.jpg').convert('L'))
rng=[]
for t in (100,120,140,155,175):
 m,n=label(im<t)
 if not m[96,103]: raise ValueError('fixed observed patch center is not in the dark component')
 y,x=np.where(m==m[96,103])
 rng.append({'threshold':t,'area':len(x),'bbox_xyxy':[int(x.min()),int(y.min()),int(x.max()),int(y.max())],'centroid_xy':[float(x.mean()),float(y.mean())]})
out={'note':'Scale of photograph component, not measured size of pierced material. Bright/dark appearance changes with illumination; nonmatched smaller features cannot be ruled out.',
     'dark_approx_threshold_sensitivity':rng}
print(json.dumps(out,indent=2))

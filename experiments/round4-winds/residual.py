"""Channel residual map for inspection only. Does not alter source files."""
from PIL import Image
from scipy.ndimage import gaussian_filter
from fetch import C
import numpy as np
im=np.asarray(Image.open(C/'hi2r.jpg')).astype(float)
im=im[80:861,775:1580]
r,g,b=im.transpose(2,0,1)
a=(r-b)
d=gaussian_filter(a,.9)-gaussian_filter(a,11)
v=gaussian_filter(g,10)-gaussian_filter(g,1.)
m=np.clip(220-d*9-v*4,0,255).astype('uint8')
Image.fromarray(m).save(C/'residual.png')

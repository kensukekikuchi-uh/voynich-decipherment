from pathlib import Path
from PIL import Image, ImageOps
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve
import numpy as np
import sys,json
A=Path(sys.argv[1])
def cut(path,b):
    return ImageOps.grayscale(Image.open(A/path).crop(b))
Ubox=(1950,1550,2150,1746)
def sharpen(im):
    a=np.asarray(im).astype(float); return a-gaussian_filter(a,4)
U=sharpen(cut('f28v.jpg',Ubox))
N=[('publish227_left','f28v_flower_center_micro_inscription_compare.png',(88,95,150,158)),
   ('publish227_right','f28v_flower_center_micro_inscription_compare.png',(330,77,398,147)),
   ('audit237_tight','audit237_f28v_micro_tight.png',(17,27,69,65))]
def ncc(U,V):
    V-=V.mean()
    k=np.ones(V.shape)
    s1,s2=[fftconvolve(Z,k,mode='valid')for Z in (U,U**2)]
    var=np.maximum(s2-s1**2/V.size,.01)
    return fftconvolve(U,V[::-1,::-1],mode='valid')/np.sqrt((V**2).sum()*var)
def solve(f,b):
    V=cut(f,b)
    r=[]
    for i in range(15,46):
      s=i/20
      for a in (-3,0,3):
        w=V.rotate(a,resample=Image.Resampling.BICUBIC,fillcolor=int(np.median(np.asarray(V))),expand=False) if a else V
        H=sharpen(w.resize(tuple(round(s*k)for k in V.size),Image.Resampling.BICUBIC))
        Y=ncc(U,H); j,i=np.unravel_index(Y.argmax(),Y.shape)
        r.append((round(float(Y[j,i]),5),s,a,int(i+Ubox[0]),int(j+Ubox[1]),H.shape[1],H.shape[0]))
    v=max(r)
    return {'crop':b,'native_search_box':Ubox,'scheme':'[NCC,scale,rotation,x,y,width,height]','peak':v}
print(json.dumps({k:solve(f,b) for k,f,b in N},indent=2,sort_keys=True))


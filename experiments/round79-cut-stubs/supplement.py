#!/usr/bin/env python3
"""Secondary fixed image measures; keep actual photography dates distinct."""
import hashlib, pathlib, sys
import numpy as np
from PIL import Image
from scipy import ndimage
p=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path('inputs')
openim=lambda f: Image.open(p/f).convert('RGB')
print('box\tx0\ty0\tx1\ty1\tpixels')
a=np.asarray(openim('f13r.jpg'))[894:1415,:79].astype(np.int16)
mask=(a[:,:,1]-a[:,:,0]>=5)&(a[:,:,1]-a[:,:,2]>=8)
lab,_=ndimage.label(mask,np.ones((3,3),dtype=int))
for j,b in enumerate(ndimage.find_objects(lab),1):
    area=int((lab[b]==j).sum())
    if area>=6:
        ys,xs=b
        print(j,xs.start,ys.start+894,xs.stop,ys.stop+894,area,sep='\t')
print('\nzone\tx,y\tmed RGB (11px square)')
samples={'raw green f13r':('f13r',23,1125),'raw brown f13r':('f13r',20,1230), 'raw upper brown f13r':('f13r',16,986),
  'strip central f13r':('f13r',132,1165),'green mapped f11v':('f11v',2582,1175),'brown mapped f11v':('f11v',2578,1280),
  'upper-brown mapped f11v':('f11v',2573,1036),'strip central f11v':('f11v',2741,1215)}
for label,(f,x,y) in samples.items():
    b=np.asarray(openim(f+'.jpg').crop((x-5,y-5,x+6,y+6)))
    print(label,f'{x},{y}',*np.median(b,axis=(0,1)).astype(int),sep='\t')
print('\nthumb\tcurrent image size\tEXIF stored size\tthumb size\tEXIF modification\tgrayscaled resize NCC\tsha256')
for f in ('f11v','f13r','f73v','f75r'):
    n=f'old-{f}.jpg'
    if not (p/n).is_file(): continue
    raw=Image.open(p/f'{f}.jpg')
    small=Image.open(p/n); e=small.getexif()
    m=np.asarray(raw.resize(small.size,Image.Resampling.LANCZOS).convert('L')).ravel()
    b=np.asarray(small.convert('L')).ravel()
    r=np.corrcoef(m,b)[0,1]
    print(f,raw.size,(e.get(256),e.get(257)),small.size,e.get(306),f'{r:.8f}',hashlib.sha256((p/n).read_bytes()).hexdigest(),sep='\t')

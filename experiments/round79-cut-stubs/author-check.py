#!/usr/bin/env python3
"""Check the exact published enhancement, if separately obtained from the author's archive."""
from pathlib import Path
import hashlib,sys
import numpy as np
from PIL import Image,ImageOps
P=Path(sys.argv[1]) if len(sys.argv)>1 else Path('inputs')
files=('f13r.jpg','author-f13-enh.png')
a,b=(Image.open(P/f).convert('RGB') for f in files)
sizing=(b.width/a.width,b.height/a.height)
print("image\tsize\tsha256")
for f,im in zip(files,(a,b)):
 print(f,*im.size,hashlib.sha256((P/f).read_bytes()).hexdigest(),sep='\t')
print('scalex,scaley',sizing)
u=np.asarray(a.resize(b.size,Image.Resampling.LANCZOS),dtype=float)
v=np.asarray(b,dtype=float)
H,W=u.shape[:2]
print('window\tn\tPearson R-G\tPearson luma')
for name,box in (
 ('claim-fraction',(0,int(.24*H),int(.03*W)+1,int(.38*H))),
 ('pale-inside-hook',(int(97*sizing[0]),int(894*sizing[1]),int(166*sizing[0]),int(1415*sizing[1]))),
 ('whole',(0,0,W,H)),
 ('away-own-text',(int(.1*W),int(.1*H),int(.8*W),int(.4*H))),
):
 x0,y0,x1,y1=box
 a=u[y0:y1,x0:x1,:];b=v[y0:y1,x0:x1,:]
 f=lambda s:(s[:,:,0]-s[:,:,1]).ravel()
 g=lambda s:(.299*s[:,:,0]+.587*s[:,:,1]+.114*s[:,:,2]).ravel()
 print(name,a.shape[0]*a.shape[1],round(np.corrcoef(f(a),f(b))[0,1],6),round(np.corrcoef(g(a),g(b))[0,1],6),sep='\t')

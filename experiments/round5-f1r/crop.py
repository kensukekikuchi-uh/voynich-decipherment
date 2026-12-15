"""Create fixed cuts, no retouching, no glyph inference. Usage: python crop.py FOLDER OUTPUT."""
from pathlib import Path
import sys
from PIL import Image
import numpy as np
src,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True)
for key,name in [('mnf','ma-border.jpg'),('u7','ma-UV7.tif'),('u15','ma-UV15.tif')]:
 i=Image.open(src/name)
 if key!='mnf':
  i=i.transpose(Image.Transpose.ROTATE_270)
 assert i.size==(6132,8176)
 a=i.crop((3900,1200,4575,5900))
 if key!='mnf':
  z=np.array(a).astype(float)
  lo,hi=np.percentile(z,[1,99])
  a=Image.fromarray(np.clip((z-lo)*255/(hi-lo),0,255).astype('uint8'))
  print(key,lo,hi)
 for y in [0,1150,2300,3450]:
  a.crop((0,y,675,y+1250)).save(out/f'{key}_{y+1200}.png')
 a.save(out/f'{key}.png')


from pathlib import Path
from PIL import Image
import os,hashlib,random,numpy as np,json
p=Path(os.environ['VOY_MARG_DATA'])
f=p/'ma-UV7.tif'
assert hashlib.sha256(f.read_bytes()).hexdigest()=='4218de4f9c1c488ca67bb9d83ac527e0480fd9aaff3639b98fb9f07f47b6a7d4'
im=Image.open(f).transpose(Image.Transpose.ROTATE_270)
ys=[940,1760,2500,5110,5770,6440];random.Random(40857).shuffle(ys)
for k,y in enumerate(ys):
 s=np.asarray(im.crop((3900,y,4575,y+660)),dtype=float)
 a,b=np.percentile(s,[1,99])
 t=p/f'm40w{k+1}.png'
 Image.fromarray(np.clip(np.rint(255*(s-a)/(b-a)),0,255).astype('u1')).save(t)
 print(k+1,y,hashlib.sha256(t.read_bytes()).hexdigest())
print('joint',hashlib.sha256(b''.join((p/f'm40w{i}.png').read_bytes() for i in range(1,7))).hexdigest())

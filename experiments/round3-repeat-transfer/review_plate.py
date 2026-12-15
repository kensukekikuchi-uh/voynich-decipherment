"""Recreate diagnostic for the uncertain f57v shapes; don't ship the original pixels."""
from image_repeat import HERE,TRAIN,polar,cut_centers
from PIL import Image,ImageDraw
from pathlib import Path
import sys,numpy as np,json
src,out=sys.argv[1:3]
cent=[*TRAIN,np.asarray(json.loads((HERE/'held-centers.json').read_text())['target_angles'])]
which=(9,10,14,16,17)
m=Image.new('RGB',(len(which)*135,4*149),(238,228,200))
d=ImageDraw.Draw(m)
for i,arr in enumerate(cent):
    a,b=arr[0]-4,arr[-1]+5
    regions=cut_centers(arr,a,polar(src,a,b),margin=1.)
    for j,p in enumerate(which):
        w=regions[p-1]
        glyph=Image.fromarray(w.astype('u1')).resize((int(w.shape[1]*1.7),133))
        m.paste(glyph,(j*135+16,i*149+15))
        d.text((j*135,i*149),f'Run {i+1}, slot {p}',fill='black')
m.save(out)

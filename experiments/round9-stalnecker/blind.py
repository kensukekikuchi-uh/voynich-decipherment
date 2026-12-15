"""Recreate blind reading card; original images must be sourced separately. Uses only unmodified isolated rectangles and x2 nearest-neighbor magnification, no paint or morphology."""
from pathlib import Path
from PIL import Image,ImageDraw
from hashlib import sha256
import os,sys
source,out=map(Path,sys.argv[1:3])
where={
 'f17v':('1006107','61070cc9fb18d90711adcab577dee66e7e7958b6733dcddb0b484d01388979ec'),
 'f30r':('1006132','df1a0812c502a83e77529d664416c5fec91f23353fd83f75f9d40c12fceb03b6'),
 'f56v':('1006185','d92ba733bf53dc49e8d81df2d1873d5f36c52f98cf67292ea43e66a844a61cc9')}
cuts=[
('f56v.1.w4',(1335,415,1610,532)),('f17v.3.w1',(811,839,1034,938)),
('f30r.11.w6',(1368,2272,1564,2396)),('f17v.1.w1',(845,677,1058,794)),
('f56v.1.w1',(823,379,1078,535)),('f30r.11.w9',(1960,2320,2149,2420))]
im=Image.new("RGB",(1200,1110),"#eeeeee");d=ImageDraw.Draw(im)
for i,(token,coords) in enumerate(cuts):
    f=token.split('.')[0];p=source/(f+'.jpg')
    if f=='f56v' and not p.exists() and 'VM_INK' in os.environ:p=Path(os.environ['VM_INK'])/'raw'/p.name
    canvas,sha=where[f];assert sha256(p.read_bytes()).hexdigest()==sha
    x0,y0,x1,y1=coords;w=x1-x0;h=y1-y0
    print(i+1,token,f'https://collections.library.yale.edu/iiif/2/{canvas}/{x0},{y0},{w},{h}/full/0/default.jpg')
    u=i%2*600;v=i//2*370
    sample=Image.open(p).crop(coords).resize((w*2,h*2),Image.Resampling.NEAREST)
    d.text((u+20,v+8),str(i+1),fill='black')
    im.paste(sample,(u+300-w,v+195-h))
im.save(out)
print('pixel sha256',sha256(im.tobytes()).hexdigest())


"""Create source-only transcription panels. Printed text and names not present."""
import io,json,os,hashlib,sys,tarfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from urllib.request import urlopen
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
D.mkdir(exist_ok=True,parents=True)
f=D/'m13phrsrc.tar.gz'
def dig(b):return hashlib.sha256(b).hexdigest()
if not f.exists():f.write_bytes(urlopen('https://arxiv.org/src/1709.01634v2',timeout=60).read())
assert dig(f.read_bytes())=='e9ec91e7f4463d87166cf902849861649d52406f75c9a789e57eb9a6aa2c7912'
tf=tarfile.open(f)
im=Image.open(io.BytesIO(tf.extractfile('appA.jpg').read())).rotate(-90,expand=True)
assert im.size==(1392,1066)
cols=[(95,295),(826,1032)];ys=[43,124,208,293,379,462,548,632,718,802,888,971,1056]
cells={}
for r in range(12):
 for c,(xa,xb) in enumerate(cols):
  if (r,c) in [(0,1),(5,1),(8,0)]:continue
  cells[str(r+1)+'AB'[c]]=[xa,ys[r]+3,xb,ys[r+1]-2]
assert len(cells)==21
order=sorted(cells,key=lambda s:dig(('ArXiv1709.01634v2|'+s).encode()))
out=Image.new('RGB',(3*429,7*202),'#696969');draw=ImageDraw.Draw(out)
font=ImageFont.load_default(size=17)
mapping={}
for k,key in enumerate(order):
 box=cells[key];crop=im.crop(box);x=k%3*429;y=k//3*202
 crop=crop.resize((crop.width*2,crop.height*2),Image.Resampling.LANCZOS)
 out.paste(crop,(x+5,y+26));draw.text((x+7,y+3),'X%02d'%(k+1),fill='white',font=font)
 mapping['X%02d'%(k+1)]={'rowcol':key,'box':box}
out.save(D/'m13-show.png')
(H/'crops.json').write_text(json.dumps(mapping,indent=2)+'\n')
print(dig((D/'m13-show.png').read_bytes()),dig((H/'crops.json').read_bytes()))


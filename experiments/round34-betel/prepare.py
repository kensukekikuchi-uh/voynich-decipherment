"""Only public scans, local reader plates. Outputs in VOY_MARG_DATA/m34anonymous. No redistributable source files."""
import sys,os,json,hashlib,io,fitz
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for f in ['LOCK','pre-visual.lock']:
 for l in Path(f).read_text().splitlines():
  id_,fn=l.split()[:2]
  assert h(Path(fn))==id_
D=Path(os.environ['VOY_MARG_DATA'])
base=D/'m34anonymous'
base.mkdir(exist_ok=True)
p=Path('../round11-italian-key/images.json')
manifest=json.loads(p.read_text()) if p.exists() else {}
urls={'m34herm.raw':'f123acd8-ddf5-4082-98a7-b6ad0b01be36','m34herm2.raw':'3c15e696-ec24-47ce-9b4e-54cb3c678280','m34longum.raw':'9336cb70-acbd-414d-821a-796798404973','m34alata.raw':'0be763e5-b38e-4803-9b3d-b82bab4a5346'}
boxes={'m34herm.raw':[265,24,1313,1537],'m34herm2.raw':[12,885,693,1937],'m34longum.raw':[85,1025,1127,1940],'m34alata.raw':[0,910,446,1763]}
data={};ob={}
def reg(k,im,fn,url):
 data[k]=im.convert('L')
 ob[k]=dict(file=fn,url=url,sha256=h(D/fn))
for f in boxes:
 im=Image.open(D/f).crop(boxes[f]);draw=ImageDraw.Draw(im)
 if f=='m34herm.raw':draw.rectangle((532,1375,1047,1487),fill='white')
 if f=='m34herm2.raw':draw.rectangle((0,931,392,1048),fill='white')
 reg(f,im,f,'https://data.nhm.ac.uk/media/'+urls[f])
d=fitz.open(D/'m34rheede.pdf')
for n in [39,41]:
 p=d[n-1];px=p.get_pixmap(matrix=fitz.Matrix(810/p.rect.width,810/p.rect.width),colorspace=fitz.csGRAY);im=Image.frombytes('L',(px.width,px.height),px.samples);dr=ImageDraw.Draw(im)
 for b in ([(643,0,809,65),(399,30,586,150)] if n==39 else [(654,0,809,55),(464,30,560,152)]):dr.rectangle(b,fill=255)
 reg('VII.'+str(15 if n==39 else 16),im,'m34rheede.pdf','https://kerala-digital-archive.sgp1.digitaloceanspaces.com/original/ee3c91d4e3f9ab16d199d8efd0c848049abc0761.pdf')
for k in 'f11r f20v f23r f23v f50r f8r f11v f20r f22v f24r f50v f8v'.split():
 fn='m11imgs/'+k+'.jpg' if k!='f24r' else 'm34v24r.jpg'
 if k in manifest: assert h(D/fn)==manifest[k]['sha256']
 reg(k,Image.open(D/fn),fn,manifest[k]['url'] if k in manifest else ('https://collections.library.yale.edu/iiif/2/1006120/full/full/0/default.jpg' if k=='f24r' else json.load(open('photos.json'))[k]['url']))
order=sorted(data,key=lambda k: hashlib.sha256(('m34-hb'+k).encode()).digest())
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',26)
for i,k in enumerate(order):
 if i%4==0:out=Image.new('L',(1060,1380 if i<16 else 690),249)
 im=data[k].copy(); im.thumbnail((514,641),Image.Resampling.LANCZOS)
 ob[k]['n']=i+1
 x=(i%2)*530;y=(i//2%2)*690
 out.paste(im,(x+(530-im.width)//2,y+38+(643-im.height)//2));ImageDraw.Draw(out).text((x+8,y+3),'R%02d'%(i+1),font=font,fill=0)
 if i%4==3 or i==len(order)-1:
  filename=base/f'Q{i//4+1}.png'
  out.save(filename);print(h(filename),filename.name)
res=json.dumps(ob,indent=2,sort_keys=True)+'\n'
if Path('photos.json').exists():assert Path('photos.json').read_text()==res
else:Path('photos.json').write_text(res)

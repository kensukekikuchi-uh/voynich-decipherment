"""Read public Yale IIIF; create local-only randomised montage for blinded classification.
Existing exact archives may be used via MSS_CACHE/{raw,color,figroute}/f3r.jpg, etc.
No drawing, glyph, source label or geometry edited; no photos in evidence bundle.
"""
from pathlib import Path
import collections,concurrent.futures as fs,json,io,os,sys,re,hashlib,time
from PIL import Image,ImageDraw,ImageFont
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs')).resolve()
cachepath=os.environ.get('MSS_CACHE')
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
M=H.parent/'calendar/yale-manifest.json'
assert sha(M)=='317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309'
base=json.loads(M.read_text())
items={'f'+x['label']['none'][0]:x['items'][0]['items'][0]['body'] for x in base['items']}
faces=[f'f{i}{s}' for i in range(1,58) if i!=12 for s in 'rv']+['f65r','f65v','f66v','f87r','f87v','f93r','f93v','f94r','f96r','f96v']
faces=sorted(faces,key=lambda x:digest(('ms408-linear-v1|'+x).encode('ascii')))
assert len(faces)==122 and all(k in items for k in faces)
F=D/'m19imgs';F.mkdir(exist_ok=True,parents=True)
T=H/'images.json'
fixed=json.loads(T.read_text()) if T.exists() else {}
def check(b,full,x):
 im=Image.open(io.BytesIO(b))
 if full:assert im.size==(x['width'],x['height'])
 else:assert im.width==555
 im.verify()
def get(k):
 x=items[k];original=x['id'];preview=original.replace('/full/full/','/full/555,/')
 fp=F/(k+'.jpg')
 if fp.is_file():
  b=fp.read_bytes();full=Image.open(io.BytesIO(b)).width>555;check(b,full,x)
 else:
  if k in fixed:options=[fixed[k]['url']]
  else:options=[preview,original]
  src=None
  old=D/'m11imgs'/(k+'.jpg')
  if old.is_file():
   b=old.read_bytes();full=Image.open(io.BytesIO(b)).width>555;check(b,full,x)
   if (original if full else preview) in options:src=old
  if src is None and cachepath:
   for parent in ('raw','color','figroute'):
    full=parent!='figroute'
    if (original if full else preview) not in options:continue
    f=Path(cachepath)/parent/(k+'.jpg')
    if not f.exists():continue
    try:b=f.read_bytes();check(b,full,x)
    except Exception:continue
    src=f;break
  if src is None:
   if '--fetch' not in sys.argv:raise FileNotFoundError(k)
   for url in options:
    try:
     b=urlopen(Request(url,headers={'User-Agent':'Yale MS 408 source comparison'}),timeout=28).read();full=url==original;check(b,full,x)
     break
    except Exception as e:print(k,type(e).__name__,str(e)[:120],flush=True)
   else:return k,None
  fp.write_bytes(b)
 item=dict(index=1+faces.index(k),url=original if full else preview,sha256=digest(b))
 if fixed:assert item==fixed[k],k
 return k,item
with fs.ThreadPoolExecutor(4) as pool:
 reg=dict(pool.map(get,faces))
missing=[k for k in reg if not reg[k]]
print('missing',len(missing),missing,'n',len(reg),flush=True)
if missing:sys.exit(1)
T.write_text(json.dumps(reg,indent=2)+'\n')
print('Registry',sha(T))
if '--reader' in sys.argv:
 O=D/'m19-reader';O.mkdir(exist_ok=True)
 for basei in range(0,len(faces),12):
  chunk=faces[basei:basei+12];cw,ch=363,510
  sheet=Image.new('RGB',(cw*4,ch*((len(chunk)+3)//4)),'#353535')
  for j,k in enumerate(chunk):
   path=F/(k+'.jpg')
   im=Image.open(path).convert('RGB')
   im.thumbnail((cw-4,ch-26),Image.Resampling.LANCZOS)
   x=(j%4)*cw;y=(j//4)*ch
   sheet.paste(im,(x+(cw-im.width)//2,y+24+(ch-26-im.height)//2))
   ImageDraw.Draw(sheet).text((x+4,y+1),'L%03d'%(basei+j+1),fill='white',font=ImageFont.load_default(size=20))
  sheet.save(O/('L%02d.jpg'%(1+basei//12)),quality=95)


 print('sheets',[(s.name,sha(s)) for s in sorted(O.glob('L*.jpg'))])

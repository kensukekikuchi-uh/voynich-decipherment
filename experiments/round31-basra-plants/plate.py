"""Exact image positions. Targets are expert-selected here and are not a test of random label incidence.
The controls are based on the same faces, leaving out targets and lines overlapping prior lower cutouts.
"""
import sys,os,hashlib,io,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
pin={'f18r':'01659aa94a6176b56c621f50c9cbe8c467836d6265a03d8edb1e97e236126e78','f99r':'f17eba5496a1b1d92f589c33ee9be256a379ec8d2bba3da1ebe2ff5a2e3e2901'}
def h(x):return hashlib.sha256(x).hexdigest()
def create(base,points):
 photos={}
 for k,a in pin.items():
  b=(Path(base)/(k+'.jpg')).read_bytes();assert h(b)==a
  photos[k]=Image.open(io.BytesIO(b))
 page=Image.new('RGB',(720,995),'white')
 d=ImageDraw.Draw(page)
 for i,p in enumerate(points):
  a,b=p['xy'];r=(a-42,b-39,a+42,b+49)
  u=photos[p['page']].crop(r).resize((168,176),Image.Resampling.LANCZOS)
  X=(i%4)*180;Y=(i//4)*199
  page.paste(u,(X+6,Y+20))
  d.text((X+7,Y+3),str(i+1).zfill(2),font=ImageFont.load_default(size=15),fill='black')
  for y in [20,185]:d.line([(X+90,Y+y),(X+90,Y+y+10)],'#d10300',width=3)
 return page.crop((0,0,720,796))
def build():
 import zipfile,csv,random
 root=Path(os.environ['VM_GLYPH'])
 z=zipfile.ZipFile(root/'glyph.zip')
 def table(f):
  with z.open('glyph-map/'+f+'.tsv')as src:yield from csv.DictReader(io.TextIOWrapper(src,encoding='utf8'),delimiter='\t')
 WL={w['word_id']:w['reading'].split()for w in table('words')if w['page']in pin and w['trust']=='auto-checked'}
 choose={'f18r':[],'f99r':[]}
 for l in table('letters'):
  if l['word_id'] not in WL or l['eva']not in ('o','y'):continue
  k=l['word_id'].split('.')[0]
  w=l['word_id']
  if w.startswith(('f18r.2.', 'f18r.11.', 'f99r.23.')):continue
  x,y=[round(float(l[xy])) for xy in ('cx','cy')]
  if k=='f99r' and y>=1600:continue
  if int(l['pixels'])<160 or l['trust']!='auto-checked':continue
  choose[k].append(dict(page=k,xy=[x,y],id=w+'#'+l['letter'],letter=l['eva'],target=False))
 picked=[]
 for k in pin:
  for a in 'oy':
   vals=sorted([x for x in choose[k]if x['letter']==a],key=lambda r:h(('T1-basra-control:'+r['id']).encode()))
   used=set()
   for x in vals:
    w=x['id'].split('#')[0]
    if w in used:continue
    used.add(w);picked.append(x)
    if len(used)==3:break
   assert len(used)==3
 for k,x,y,a in [('f18r.2.w3',787,572,'y'),('f18r.11.w2',709,1192,'o'),('f99r.23.w1',1300,1164,'o')]:
  picked.append(dict(page=k.split('.')[0],xy=[x,y],id=k+'#3',letter=a,target=True))
 return sorted(picked,key=lambda r:h(('T1-basra-blind:'+r['id']).encode()))
if __name__=='__main__':
 cached=json.loads(Path('points.json').read_text())if Path('points.json').exists()else None
 if '--build'in sys.argv:
  a=build()
  if cached is None:print(json.dumps(a,sort_keys=True,indent=2))
  else:assert cached==a
 else:
  a=cached
  d=create(os.environ['VM_YALE'],a)
  b=io.BytesIO();d.save(b,format='PNG')
  print(h(b.getvalue()),d.size)
  if 'VM_PLATE'in os.environ:
   with Path(os.environ['VM_PLATE']).open('xb')as f:f.write(b.getvalue())

"""Auxiliary only. Place 3 ambiguous sites among 16 controls without consulting their raw widths."""
import os,hashlib,sys,zipfile,json
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from PIL import Image, ImageDraw, ImageFont
R=Path(os.environ.get("VM_ROOT",Path(__file__).resolve().parent.parent))
D=Path(os.environ.get("VM_INK","/tmp/vm-units"))
ST=Path(os.environ.get("SANTIAGO",".."))
sys.path.insert(0,str(R/'round2-units'))
from prepare import table,MAP,MAPSHA,FILES,transfile,digest
def h(x):return hashlib.sha256(str(x).encode('ascii')).hexdigest()
NAMES=[('f87r',5,6,0),('f95r1',11,5,1),('f101r',3,22,1)]
WINDOW={'f87r':('a',1150,650),'f94v+f95r':('b',3700,1060),'f100v+f101r':('c',6500,1800)}
def points():
 x=np.load(R/'round2-units'/'ink_features.npz',allow_pickle=False)['points']
 ind={(str(r['page']),int(r['no']),int(r['word']),int(r['j'])):r for r in x if r['pair'] in ('sa','ld')}
 controls=[]
 for pair in ('sa','ld'):
  for tag in [0,1]:
   pool=[k for k,r in ind.items() if r['raw_gap']>=0 and r['zl']==r['it']==r['rf']==tag and r['pair']==pair and r['page'] not in ('f1r','f76r','f111r')]
   pool=sorted(pool,key=lambda k:(ind[k]['sect'] not in ('H','P'),h(('blind-24752243',k))))
   used=set()
   for k in pool:
    if k[:2] not in used:
     used.add(k[:2]);controls.append(k)
     if len(used)==4:break
 assert len(controls)==16
 panel=sorted(NAMES+controls,key=lambda k:h(('grid-24752243',k)))
 return panel,ind
def coords():
 panel,ind=points()
 locs={f'{p}.{n}'for p,n,w,j in panel}
 words=defaultdict(list)
 assert digest(MAP)==MAPSHA
 with zipfile.ZipFile(MAP)as z:
  names={r['image']:r for r in table(z,'pages')}
  for rec in table(z,'letters'):
   key=rec['word_id'].rsplit('.',1)[0]
   if key in locs and rec['cx'] and rec['cy']:
    words[key].append((int(round(float(rec['cx']))),int(round(float(rec['cy']))),rec['eva'],rec['image']))
 packet=[]
 for i,k in enumerate(panel,1):
  p,n,w,j=k
  r=ind[k]
  xl,xr=int(r['xc']),int(r['xd'])
  loc=f'{p}.{n}'
  def glyph(x,e):return min((a for a in words[loc]if a[2]==e),key=lambda a:abs(a[0]-x))
  a,b=glyph(xl,r['pair'][0]),glyph(xr,r['pair'][1])
  assert abs(a[0]-xl)<=1 and abs(b[0]-xr)<=1 and a[3]==b[3],(i,a,b,xl,xr)
  img=names[a[3]];midy=round((a[1]+b[1])/2);midx=round((xl+xr)/2)
  packet.append(dict(index=i,key=k,pair=str(r['pair']),target=k in NAMES,refs=[int(r[g]) for g in ('zl','it','rf')],label=loc,page=img['image'],sha=img['sha256'],url=img['iiif_image'],xc=xl,xd=xr,height=float(r['h']),mid=[midx,midy],source_control_family=str(r['sect'])))
 return packet
def make_image(pk):
 # crop in native scale; no synthetic red signal enters the evidence box.
 view=Image.new('RGB',(1260,5*190),'white');draw=ImageDraw.Draw(view)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
 for p in pk:
  src=D/'raw'/(p['page']+'.jpg')
  ax,ay=p['mid'];i=p['index'];dx=0;dy=0
  if not p['target']:assert digest(src)==p['sha']
  else:
   code,dx,dy=WINDOW[p['page']]
   src=ST/'details'/(code+'.jpg')
  w=round(3.2*p['height']);h1=round(1.60*p['height'])
  jpg=Image.open(src)
  x=ax-dx;y=ay-dy
  assert min(x-w,y-h1)>=0 and x+w<=jpg.width and y+h1<=jpg.height
  crop=jpg.crop((x-w,y-h1,x+w,y+h1)).resize((304,152),Image.Resampling.LANCZOS)
  c=(i-1)%4*315;t=(i-1)//4*190
  view.paste(crop,(c+5,t+27));draw.text((c+8,t+3),str(i).zfill(2),fill='black',font=font)
  draw.rectangle((c+155,t+11,c+159,t+24),fill='#a0271f')
  draw.rectangle((c+155,t+181,c+159,t+188),fill='#a0271f')
 view.save(ST/'blind.png')
if __name__=='__main__':
 pk=coords()
 with open('panel.json','w')as fp:json.dump(pk,fp,sort_keys=True,indent=2)
 print('panel',digest(Path('panel.json')))
 if '--grid' in sys.argv:
  make_image(pk)
  print('grid',digest(ST/'blind.png'))


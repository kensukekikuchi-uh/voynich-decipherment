"""Rebuild private analytical crops from public Yale scans; publish coordinates only."""
from pathlib import Path
from hashlib import sha256
import os,sys,json,subprocess,fitz
from PIL import Image,ImageDraw
D=Path(__file__).resolve().parent
C=Path(os.environ.get('LEAF_CACHE','/tmp/voy_rv'))
P=D.parent.parent/'voy_marginal'
HURL='https://www.rainer-hannig.com/app/download/15835537224/Voynich_Hebr%C3%A4isch_von_Rainer%2BHannig_7_6_20.pdf?t=1702590245'
HKEY='86fa8e75a815b7b73ef989195e7f941d223e4a8602872a3bffb51b27767fabe5'
SCANS={
'f1r':(1006076,'d02e73e9d81daa461d39beda0340b2acccadcd9db898605fc00b4f126e3e60bf',Path('/tmp/vm-units/raw/f1r.jpg')),
'f2r':(1006078,'826533a0760798acf5a4caa01ac29fe95eb1ed13a9fb26ac82900a8aea11d53f',Path('/tmp/vm-units/color/f2r.jpg')),
'f2v':(1006079,'ae2e9591c75389fe093e7f35d5c670781d196c253d472030dd4a1d1c86ae1cb7',P/'m16img/f2v.jpg'),
'f3v':(1006081,'b9c19a872d6456fa58f76f15dec1d61bc80cc353fceff33f11abdaae87ce199e',P/'m16img/f3v.jpg'),
'f17r':(1006106,'9ed091881b24f31504a5daa064c131f06b0bce10e8346f3dbe20de6cdaf2452f',P/'1006106.jpg'),
'f27r':(1006126,'978616e82efb3a452075ab98f7cde7351c373af0ecf668896c77af4f48abb9d5',C/'1006126.jpg')}
# Geometry near Allen words.tsv boxes, also the unstated right indented line f1r.21 and the right part of dor,chol,daiin.
BOX={'f1r.21':(2120,2250,2345,2355),'f2v.5l':(980,2210,1186,2300),'f17r.11':(1158,1428,1363,1528),
'f27r.11l':(615,2596,826,2695),'f2r.1':(884,484,1031,567),'f2v.2':(2233,782,2420,856),
'f2v.3':(2252,850,2419,932),'f2v.5r':(2272,2223,2438,2319),'f27r.3':(1622,700,1822,795),
'f1r.20':(1077,2209,1243,2310),'f2r.5':(1979,805,2115,889),'f27r.11r':(1444,2575,1603,2673)}
CTX={'f1r.21':(1920,2222,2373,2365),'f2r.1':(401,400,1848,666),'f2v.5':(607,2154,2450,2337),
'f3v.3':(1090,535,1594,718),'f3v.11':(1360,1243,1950,1394),'f17r.11':(347,1399,1391,1554),'f27r.11':(422,2568,1635,2717)}
def sha(b):return sha256(b).hexdigest()
def get(name,u,h,alt=None):
 p=C/name
 for q in [p,alt]:
  if q and q.is_file() and sha(q.read_bytes())==h:return q
 if '--fetch' not in sys.argv:raise FileNotFoundError((name,u))
 C.mkdir(exist_ok=True,parents=True)
 b=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','480',u]);assert sha(b)==h
 with p.open('xb')as f:f.write(b)
 return p
def paper():
 p=fitz.open(get('hannig.pdf',HURL,HKEY));assert p.page_count==64
 key={17:'1op',38:'okoe.8aM',44:'29.8aM.1ç9',52:'8aM',54:'8oeo89',56:'h98an9.9g1oe.8am.ok1ae.9j1am.Hoes9',57:'9j1am'}
 for j,k in key.items():
  s=''.join(chr(ord(x)-0xf000) if 0xf000<=ord(x)<0xf100 else x for x in p[j].get_text())
  assert k in s,(j,k)
 return key
def main():
 C.mkdir(exist_ok=True,parents=True)
 poses={};ims={};rec={}
 for face,(n,h,alt)in SCANS.items():
  u=f'https://collections.library.yale.edu/iiif/2/{n}/full/full/0/default.jpg'
  im=Image.open(get(f'{n}.jpg',u,h,alt));ims[face]=im;rec[face]=dict(url=u,size=im.size,sha256=h)
 sheet=Image.new('RGB',(3*510,4*242),'#fff');draw=ImageDraw.Draw(sheet)
 for i,l in enumerate(sorted(BOX,key=lambda s:sha(('han12:'+s).encode()))):
  im=ims[l.split('.')[0]].crop(BOX[l]);w,h=im.size;im=im.resize((w*2,h*2),Image.Resampling.BICUBIC)
  x=i%3*510;y=i//3*242;draw.text((x+6,y+6),f'{i+1:02}',fill='black')
  sheet.paste(im,(x+255-w,y+127-h));poses[f'{i+1:02}']=dict(location=l,box=BOX[l])
 sheet.save(C/'han-mark.png')
 for l,b in CTX.items():ims[l.split('.')[0]].crop(b).save(C/('han-'+l+'.png'))
 rec=dict(public=rec,plate_boxes=CTX,blind=poses,crop_sheet_sha256=sha((C/'han-mark.png').read_bytes()),pdf=dict(url=HURL,sha256=HKEY,checks=paper()))
 (D/'plates.json').write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n')
 print(rec['crop_sheet_sha256'])
if __name__=='__main__':main()

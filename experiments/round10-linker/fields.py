from PIL import Image
from pathlib import Path
from urllib.request import urlopen
import json,hashlib,os,sys
D=Path(os.environ.get('VOY_MARG_DATA','inputs')).resolve()
def sha(x):return hashlib.sha256(x).hexdigest()
H=Path(__file__).resolve().parent
urls={
 "mif006.jpg": "https://images.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001-000-00013.jp2/full/2100,/0/default.jpg",
 "mif069.jpg": "https://images.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001-000-00139.jp2/full/2100,/0/default.jpg",
 "mif161.jpg": "https://images.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001-000-00323.jp2/full/2100,/0/default.jpg",
 "mif006-det.jpg": "https://images.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001-000-00013.jp2/1110,6640,1600,640/full/0/default.jpg",
 "mif069-det.jpg": "https://images.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001-000-00139.jp2/650,6220,1900,420/full/0/default.jpg",
 "mif161-det.jpg": "https://images.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001-000-00323.jp2/488,1280,1936,480/full/0/default.jpg"
}
aux=json.loads((H.parent/'round9-margin-lexicon'/'registered.json').read_text())['inputs']
for x in ('mje-meta.xml','mje159-detail.jpg','mje139-detail.jpg'):
 urls[x]=aux[x]['source']
if '--fetch' in sys.argv:D.mkdir(exist_ok=True,parents=True)
files={}
for name,url in urls.items():
 p=D/name
 if '--fetch' in sys.argv and not p.exists():p.write_bytes(urlopen(url,timeout=60).read())
 files[name]=dict(url=url,sha256=sha(p.read_bytes()))
 if name in aux:assert aux[name]['sha256']==files[name]['sha256']
crop={
 'BASE':('mje159-detail',(655,374,830,515)),
 'A':('mje139-detail',(736,213,905,293)),
 'B':('mif069-det',(758,142,898,238)),
 'C':('mje139-detail',(1447,142,1508,209)),
 'D':('mif161-det',(437,166,564,265)),
 'E':('mje139-detail',(995,298,1203,372)),
 'F':('mif006-det',(812,337,954,438)),
 'G':('mje139-detail',(1161,233,1212,293)),
 'H':('mje139-detail',(8,299,184,389))}
out={}
for tag,(f,b) in crop.items():
 im=Image.open(D/(f+'.jpg')).crop(b)
 out[tag]=dict(source=f+'.jpg',box=b,pixel_sha256=sha(im.tobytes()))
 if '--reader' in sys.argv:
  (D/'mif-reader').mkdir(exist_ok=True)
  im.save(D/'mif-reader'/(tag+'.png'))
reg=dict(files=files,crops=out)
target=H/'bound.json'
if target.exists() and json.loads(target.read_text())!=json.loads(json.dumps(reg)):raise SystemExit('Input versions differ')
target.write_text(json.dumps(reg,indent=2)+'\n');print(sha(target.read_bytes()))


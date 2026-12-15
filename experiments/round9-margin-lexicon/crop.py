from pathlib import Path
from PIL import Image
import os,sys,json,hashlib
from urllib.request import urlopen
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs')).resolve()
def sha(b):return hashlib.sha256(b).hexdigest()
urls={'mje-meta.xml':'https://services.cudl.lib.cam.ac.uk/v1/metadata/tei/MS-JESUS-COLLEGE-Q-D-00001/','mje-manifest.json':'https://cudl.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001'}
base='https://images.lib.cam.ac.uk/iiif/MS-JESUS-COLLEGE-Q-D-00001-000-00'
for suffix,n,region,size in [('159','319','full','2100,'),('139','279','full','2100,'),('159-detail','319','840,7100,1460,660','full'),('139-detail','279','640,2850,3560,704','2000,'),('139-l','279','620,2840,1880,728','full'),('139-r','279','2410,2840,1850,728','full')]:
 urls['mje'+suffix+'.jpg']=f'{base}{n}.jp2/{region}/{size}/0/default.jpg'
records={}
if '--fetch' in sys.argv:D.mkdir(parents=True,exist_ok=True)
for f,url in urls.items():
 p=D/f
 if '--fetch' in sys.argv and not p.exists():
  b=urlopen(url,timeout=60).read()
  if f.endswith('.jpg') and b[:2]!=b'\xff\xd8':raise SystemExit('no JPEG '+url)
  p.write_bytes(b)
 records[f]=dict(source=url,sha256=sha(p.read_bytes()))
fields={'L1':['159-detail',(192,289,667,512)],'R1':['159-detail',(825,371,1228,650)],
 'L2':['139-l',(566,380,1320,556)],'R2':['139-detail',(894,206,1190,308)],
 'L3':['139-r',(375,381,1563,560)],'R3':['139-l',(322,532,1147,706)],
 'L4':['139-l',(1197,535,1798,693)],'R4':['139-r',(350,522,936,683)]}
obs={}
for label,(suffix,box) in fields.items():
 im=Image.open(D/f'mje{suffix}.jpg').crop(box)
 obs[label]=dict(suffix=suffix,box=box,pixel_sha256=sha(im.tobytes()))
 if '--reader' in sys.argv:
  reader=D/'mje-reader';reader.mkdir(exist_ok=True)
  im.save(reader/(label+'.png'))
data=dict(inputs=records,spec=obs,pairs=[['L1','R1'],['L2','R2'],['L3','R3'],['L4','R4']])
target=H/'registered.json'
if target.exists() and data['inputs']!=json.loads(target.read_text())['inputs']:raise SystemExit('New input versions; stop')
target.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print(sha(target.read_bytes()))


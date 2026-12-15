"""Image location checks for the two historical plates in Bax Figure 20."""
from pathlib import Path
from hashlib import sha256
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw
import sys,subprocess,os,io,json
D=Path(__file__).resolve().parent
C=Path(os.environ.get('LEAF_CACHE','/tmp/voy_rv'))
def grab(name,url):
 C.mkdir(parents=True,exist_ok=True)
 p=C/('bax-'+name)
 if not p.exists():
  assert '--fetch'in sys.argv
  b=subprocess.check_output(['curl','--max-time','80','--retry','1','--max-filesize','8000000','-fsSL',url])
  if name.endswith('.jpg'):Image.open(io.BytesIO(b)).verify()
  elif name.endswith('.json'):assert 'sequences'in json.loads(b)
  elif name.endswith('.pdf'):assert b.startswith(b'%PDF-')
  else:raise ValueError(name)
  with p.open('xb')as f:f.write(b)
 return p
def sha(p):return sha256(p.read_bytes()).hexdigest()
princ='https://figgy.princeton.edu/concern/scanned_resources/159ba3f9-feab-49dd-bc71-ca08995006d9/manifest'
bax='https://projectavalon.net/lib/Stephen%20Bax%20-%20A%20proposed%20partial%20decoding%20of%20the%20Voynich%20script.pdf'
def plate(lab):
 i=int(lab[1:]);page=None
 if lab[0]=='P':
  m=json.loads(grab('princ-manifest.json',princ).read_text());c=m['sequences'][0]['canvases'][i-1]
  url=c['images'][0]['resource']['service']['@id']+'/full/950,/0/default.jpg'
  name='princeton-p%d.jpg'%i;page=c['label']
 elif lab[0]=='L':
  url=('https://upload.wikimedia.org/wikipedia/commons/thumb/a/ae/Or._289.pdf/page%d-960px-Or._289.pdf.jpg'%i)
  name='leiden-p%d.jpg'%i
 else:raise ValueError(lab)
 f=grab(name,url);im=Image.open(f)
 return f,dict(name=name,url=url,sha256=sha(f),folio_label=page,size=list(im.size))
def small(loc):
 try:
  p,w=plate(loc);print(loc,w['size'],flush=True)
  im=Image.open(p);im.thumbnail((220,278));return im
 except Exception as e:print('missing',loc,str(e)[:120],flush=True)
def proof(labs):
 cols=4
 a=Image.new('RGB',(230*cols,302*((len(labs)+cols-1)//cols)),'white')
 d=ImageDraw.Draw(a)
 with ThreadPoolExecutor(3)as pool:
  for i,im in enumerate(pool.map(small,labs)):
   x,y=(i%cols)*230,(i//cols)*302;d.text((x+12,y+4),labs[i],fill='black')
   if im:a.paste(im,(x+3,y+18))
 a.save(C/('bax-'+labs[0]+'-preview.jpg'),quality=91)
if __name__=='__main__':proof([s for s in sys.argv[1:] if not s.startswith('--')])

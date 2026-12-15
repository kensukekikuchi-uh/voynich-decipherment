"""Acquisition of positive colour-note controls and test pairs for non-generative visual and geometrical analysis. Cache originals privately."""
from pathlib import Path
import csv,io,hashlib,os,json,zipfile,subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
D=Path(os.environ.get('COLOR_CACHE','/tmp/vm-units/color'))
D.mkdir(parents=True,exist_ok=True)
V=Path(os.environ.get('VM_INK','/tmp/vm-units'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fetch(x):
 name,url=x
 p=D/name
 if name.startswith('f') and (V/'raw'/name).exists():p=V/'raw'/name
 if name=='glyph.zip' and (V/name).exists():p=V/name
 if not p.exists():
  assert url.startswith(('https://collections.library.yale.edu/iiif/2/', 'https://iiif.durham.ac.uk/', 'https://ryanallen.com/', 'https://digital.blb-karlsruhe.de/'))
  b=subprocess.check_output(['curl','-sSfL','--max-time','540','--retry','1','--max-filesize','140000000',url])
  with p.open('xb') as f:f.write(b)
 rec=dict(url=url,sha=sha(p))
 if name.endswith('.jpg'):
  im=Image.open(p);rec['size']=im.size;im.verify()
 return p,rec
DURHAM='https://iiif.durham.ac.uk/manifests/trifle/32150/t1/mj/d4/t1mjd472w620/manifest'
LEAVES='1v 2r 2v 4r 7r 9v 20r 29r 32r 99v'.split()
def path(tag):
 p=V/'raw'/f'{tag}.jpg'
 return p if p.exists() else D/f'{tag}.jpg'
def main():
 dz,du=fetch(('dur.json',DURHAM))
 p,src=fetch(('glyph.zip','https://ryanallen.com/voynich/glyph-map/glyph-map.zip'))
 assert sha(p)=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
 rec={'dur.json':du,'glyph.zip':src}
 with zipfile.ZipFile(p) as z:
  places={r['image']:r for r in csv.DictReader(io.StringIO(z.read('glyph-map/pages.tsv').decode()),delimiter='\t')}
 todo={}
 for c in json.loads(dz.read_text())['sequences'][0]['canvases']:
  tag=c['label']
  if tag in ['f.32v','f.49r','f.107v','f.114v']:
   todo['dur'+tag[2:]+'.jpg']=c['images'][0]['resource']['@id']
 for name in LEAVES:
  for face in 'rv':
   folio='f'+name[:-1]+face
   todo[folio+'.jpg']=places[folio]['iiif_image']
 with ThreadPoolExecutor(max_workers=3) as pool:
  jobs={k:pool.submit(fetch,(k,v)) for k,v in todo.items()}
  for k,f in jobs.items():
   try:
    im,candidate=f.result()
    if k.startswith('f'):assert candidate['sha']==places[k[:-4]]['sha256']
    rec[k]=candidate
    print(k,*rec[k]['size'],flush=True)
   except Exception as e:print(k,'error',str(e)[:150])
 assert sorted(todo)==sorted(k for k in rec if k.endswith('.jpg'))
 p=Path('sources.json');s=json.dumps(rec,sort_keys=True,indent=1)+'\n'
 if p.exists():assert p.read_text()==s
 else:p.write_text(s)
if __name__=='__main__':main()


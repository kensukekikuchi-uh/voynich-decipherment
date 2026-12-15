from pathlib import Path
import sys, os, json, re, hashlib, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
C=Path(os.environ.get('STAR_CACHE','/tmp/voy_stars'));C.mkdir(exist_ok=True,parents=True)
def take(f,url):
 p=C/f
 if not p.exists():
  tmp=p.with_name(p.name+'.part')
  q=sp.run(['curl','--max-time','100','--retry','1','-fsSL',url,'-o',str(tmp)],capture_output=True)
  if q.returncode:print('FAIL',f,q.stderr.decode()[:85],flush=True);return None
  if p.suffix=='.jpg':assert tmp.read_bytes()[-2:]==bytes([255,217])
  tmp.replace(p)
 return dict(file=f,url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),size=p.stat().st_size)
def one(row):
 from PIL import Image
 panel,iiif,ref=row
 q=take(panel+'.jpg',iiif+'/full/!1300,1600/0/default.jpg')
 if q:
    im=Image.open(C/(panel+'.jpg'));im.load();q.update(ref=ref,dimensions=im.size)
    print(panel,im.size,flush=True)
 return q
def candidates():
 a=take('Yale408.json','https://collections.library.yale.edu/manifests/2002046')
 doc=json.loads((C/a['file']).read_text())
 rows=[]
 for d in doc['items']:
    s=list(d['label'].values())[0][0]
    if not re.fullmatch('(?:10[3-8]|11[1-5])[rv]|116r',s):continue
    rows.append(('f'+s,d['items'][0]['items'][0]['body']['service'][0]['@id'],d['id']))
 assert len(rows)==23
 return a,rows
if __name__=='__main__':
 a,rows=candidates()
 with ThreadPoolExecutor(3) as pool:
    q=[v for v in pool.map(one,rows) if v]
 print('pages',len(q))
 if len(q)==23: Path('star_plates.json').write_text(json.dumps([a]+q,indent=2)+'\n')

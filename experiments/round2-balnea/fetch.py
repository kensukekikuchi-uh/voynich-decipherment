"""Public facsimiles only. No redistribution. Cache and original URL manifest."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib as h,subprocess as sp,os,re,json,sys
from PIL import Image
D=Path(os.environ.get("BALNEA_CACHE","/tmp/voy_balnea"))
D.mkdir(exist_ok=True,parents=True)
def get(t):
 k,url,reference=t
 f=D/k
 if not f.exists() or f.stat().st_size<400:
  p=sp.run(['curl','-fsSL','--retry','1','--max-time','33','-o',str(f),url],capture_output=True)
  if p.returncode:
   print('FAIL',k,p.stderr.decode()[:120],flush=True)
   return None
 if k.endswith('.jpg'):
  a=Image.open(f);a.verify()
  size=a.size
 else:size=f.stat().st_size
 return dict(file=k,url=url,reference=reference,sha256=h.sha256(f.read_bytes()).hexdigest(),size=size)
def url(k):
 return 'https://ica.themorgan.org/manuscript/page/%d/77063'%k
def run(rows,label):
 with ThreadPoolExecutor(4) as P:results=[r for r in P.map(get,rows) if r is not None]
 Path(f'sources_{label}.json').write_text(json.dumps(results,indent=2))
 print('OK',label,len(results),'/',len(rows),flush=True)
if __name__=='__main__':
 v='https://collections.library.yale.edu/manifests/2002046'
 get(('V.json',v,v))
 rows=[]
 for row in json.loads((D/'V.json').read_text())['items']:
  l=list(row['label'].values())[0][0]
  n=re.fullmatch(r'(?:f\.\s*)?(7[5-9]|8[0-4])([rv])',l)
  if n:
   base=row['items'][0]['items'][0]['body']['service'][0]['@id']
   rows.append((f'V{n[1]}{n[2]}.jpg',base+'/full/!900,1200/0/default.jpg',row['id']))
 assert len(rows)==20
 run(rows,'V')
 run([(f'M{k}.html',url(k),url(k)) for k in range(1,38)],'MC')
 run([(f'M{k+1}r.jpg','https://ica.themorgan.org/icaimages/7/g74.%03dr.jpg'%(k+1),url(k)) for k in range(1,31)],'M')

from pathlib import Path
import json,subprocess as sp,hashlib,os
from concurrent.futures import ThreadPoolExecutor
C=Path(os.environ.get('APPARATUS_CACHE','/tmp/voy_apparatus')); C.mkdir(exist_ok=True,parents=True)
catalogs={22:'ugn23v6p',707:'qwjwkdv7',708:'xejqvxgr',513:'axpczt3t'}
def fetch(f,url):
 p=C/f
 if not p.exists() or (p.suffix=='.jpg' and p.read_bytes()[-2:]!=bytes([255,217])):
  tmp=p.with_name(p.name+'.part')
  q=sp.run(['curl','--max-time','140','--retry','1','-fsSL',url,'-o',str(tmp)],capture_output=True)
  if q.returncode:print('FAIL',f,q.stderr.decode()[:85],flush=True);return None
  if p.suffix=='.jpg':assert tmp.read_bytes()[-2:]==bytes([255,217])
  tmp.replace(p)
 return dict(file=f,url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),size=p.stat().st_size)
def one(w):
 i=catalogs[w]
 a='https://api.wellcomecollection.org/catalogue/v2/works/'+i+'?include=items,identifiers'
 j=fetch(f'MS{w}.json',a)
 if not j:return
 d=json.loads((C/j['file']).read_text())
 j.update(work=i,ms=w,public='https://wellcomecollection.org/works/'+i)
 print(w,d.get('title'),str(d.get('items',[]))[:550],flush=True)
 return j
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:
  rows=[r for r in pool.map(one,catalogs) if r]
 Path('catalogs.json').write_text(json.dumps(rows,indent=2)+'\n')

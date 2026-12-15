import pathlib, subprocess, hashlib, json, concurrent.futures as cf, os, re
import html
from PIL import Image
cache=pathlib.Path(os.environ.get('PLANT_CACHE','/tmp/vm-units/plant'))
idx={}
def get(pair):
 k,url=pair
 assert url.startswith(('https://www.themorgan.org/','https://ica.themorgan.org/','https://bl.digirati.io/','https://dlcs.bl.digirati.io/','https://collections.library.yale.edu/')),url
 p=cache/k
 if not p.exists():
  cache.mkdir(parents=True,exist_ok=True)
  t=p.with_suffix('.tmp')
  subprocess.run(['curl','-sSfL','--retry','1','--max-time','180','-o',str(t),url],check=True)
  t.rename(p)
 raw=p.read_bytes()
 idx[k]=dict(url=url,sha256=hashlib.sha256(raw).hexdigest())
 if k.endswith('.jpg'):
  im=Image.open(p);im.verify();idx[k]['dimensions']=im.size
  print(k,im.size,flush=True)
 return raw
def run(d):
 with cf.ThreadPoolExecutor(max_workers=4) as ex:
  for f in cf.as_completed([ex.submit(get,i) for i in d.items()]):
   if f.exception():print(f.exception(),flush=True)
def main():
 d={k+'-sm.jpg':f'https://collections.library.yale.edu/iiif/2/{i}/full/820,/0/default.jpg' for k,i in [('96v',1006245),('99r',1006246),('100r',1006248)]}
 d['94.jpg']='https://collections.library.yale.edu/iiif/2/1006246/550,2390,650,280/full/0/default.jpg'
 d['116.jpg']='https://collections.library.yale.edu/iiif/2/1006248/360,74,956,631/full/0/default.jpg'
 run(d)
 assert set(idx)==set(d)
 p=pathlib.Path('images.json')
 if not p.exists():p.write_text(json.dumps(idx,sort_keys=True,indent=1)+'\n')
 else:
  saved=json.loads(p.read_text())
  for k in idx:
   assert saved[k]['url']==idx[k]['url']
   if saved[k]['sha256']!=idx[k]['sha256']:print('changed, check image:',k)
if __name__=='__main__':main()

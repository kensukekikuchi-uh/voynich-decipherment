import pathlib, subprocess, hashlib, json, concurrent.futures as cf, os, re
import html
from PIL import Image
cache=pathlib.Path(os.environ.get('PLANT_CACHE','/tmp/vm-units/plant'))
idx={}
def get(pair):
 k,url=pair
 assert url.startswith(('https://vecchiosito.bnnonline.it/', 'https://tulip.hort.purdue.edu/','https://ica.themorgan.org/','https://bl.digirati.io/','https://dlcs.bl.digirati.io/','https://collections.library.yale.edu/')),url
 p=cache/k
 if not p.exists():
  cache.mkdir(parents=True,exist_ok=True)
  t=p.with_suffix('.tmp')
  subprocess.run(['curl','-sSfL','--retry','1','--max-time','90','-o',str(t),url],check=True)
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
def roman(k):
 out=''
 for n,nm in [(100,'C'),(90,'XC'),(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]:
  out+=nm*(k//n);k%=n
 return out
plates=list(range(25,50))+[82,84,87,90,138,146]
def main():
 d={'napdb.html':'https://tulip.hort.purdue.edu/herbalimages/results.php?manuscript=NAP',
 'napstory.html':'https://vecchiosito.bnnonline.it/biblvir/dioscoride/index.htm'}
 run(d)
 h=(cache/'napstory.html').read_text(encoding='latin-1')
 for n in plates:
  suffix=roman(n)
  match=re.search('pages/([^"]*?[_]'+suffix+'[.]htm)',h)
  if not match:print('link missing',n);continue
  file=match[1][:-4]+'.jpg'
  d['nap'+suffix+'.jpg']='https://vecchiosito.bnnonline.it/biblvir/dioscoride/images/'+file
 run({k:v for k,v in d.items() if k not in idx})
 q=pathlib.Path('sources.json')
 if not q.exists(): q.write_text(json.dumps(idx,sort_keys=True,indent=1)+'\n')
 else:
  saved=json.loads(q.read_text())
  for k in sorted(saved):
   assert idx[k]['url']==saved[k]['url']
   if idx[k]['sha256']!=saved[k]['sha256']: print('changed, check source',k)
if __name__=='__main__':main()

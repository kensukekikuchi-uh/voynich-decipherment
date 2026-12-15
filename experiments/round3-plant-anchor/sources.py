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
  subprocess.run(['curl','-sSfL','--retry','1','--max-time','40','-o',str(t),url],check=True)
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
 d={'B.json':'https://bl.digirati.io/iiif/ark:/81055/vdc_100059906235.0x000001',
    '1v.jpg':'https://collections.library.yale.edu/iiif/2/1006077/full/555,/0/default.jpg',
    '37v.jpg':'https://collections.library.yale.edu/iiif/2/1006147/full/690,/0/default.jpg',
    '102r.jpg':'https://collections.library.yale.edu/iiif/2/1006251/full/1500,/0/default.jpg',
    'pair.jpg':'https://collections.library.yale.edu/iiif/2/1006251/2890,2190,2380,1280/1100,/0/default.jpg',
    **{f'i{i}.html':f'https://ica.themorgan.org/manuscript/page/{i}/143825' for i in [186,187,188,192,193,507,508]}}
 run(d)
 s={}
 for i in json.loads((cache/'B.json').read_text())['items']:
  lbl=list(i['label'].values())[0][0]
  if re.search(r'57v|58r|58v',lbl):
   body=i['items'][0]['items'][0]['body'];s['B'+lbl.split('.')[-1]+'.jpg']=body['id']
   if '58r' in lbl:s['B58rcrop.jpg']=body['service'][0]['@id']+'/2450,2450,2300,3600/1170,/0/default.jpg'
 for k in sorted(idx):
  if k.startswith('i'):
   page=html.unescape((cache/k).read_text())
   url=re.search('name="ZOOMIMAGE" content="(http[^"]+)"',page).group(1).replace('http:','https:')
   h=re.findall(r'.{0,70}inscribed.{0,40}',re.sub('<[^>]+>',' ',page))
   print(k,url,h,flush=True)
   if k in ('i186.html','i187.html','i192.html','i507.html'):s[url.split('/')[-1]]=url
 run(s)
 assert (set(d)|set(s))==set(idx)
 path=pathlib.Path('sources.json')
 if not path.exists():
  path.write_text(json.dumps(idx,sort_keys=True,indent=1)+'\n')
 else:
  saved=json.loads(path.read_text())
  for k in sorted(idx):
   assert saved[k]['url']==idx[k]['url']
   if saved[k]['sha256']!=idx[k]['sha256']:print('changed, check source:',k)
if __name__=='__main__':main()

import pathlib, subprocess, hashlib, json, concurrent.futures as cf, os, re
import html
from PIL import Image
cache=pathlib.Path(os.environ.get('PLANT_CACHE','/tmp/vm-units/plant'))
idx={}
def get(pair):
 k,url=pair
 assert url.startswith(('https://archive.org/', 'https://tulip.hort.purdue.edu/','https://ica.themorgan.org/','https://bl.digirati.io/','https://dlcs.bl.digirati.io/','https://collections.library.yale.edu/')),url
 p=cache/k
 if not p.exists():
  cache.mkdir(parents=True,exist_ok=True)
  t=p.with_suffix('.tmp')
  subprocess.run(['curl','-sSfL','--retry','1','--max-time','135','-o',str(t),url],check=True)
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
 codes=[261,56,279,58,187,262,57]
 d={'B.json':'https://bl.digirati.io/iiif/ark:/81055/vdc_100059906235.0x000001',
 'oe.txt':'https://archive.org/download/leechdomswortcun01cock/leechdomswortcun01cock_djvu.txt',
 'htmorgan.html':'https://tulip.hort.purdue.edu/herbalimages/results.php?manuscript=M.652',
 **{f'i{i}.html':f'https://ica.themorgan.org/manuscript/page/{i}/143825' for i in codes}}
 run(d)
 s={}
 for i in json.loads((cache/'B.json').read_text())['items']:
  lbl=list(i['label'].values())[0][0]
  if lbl in ['f.29r','f.29v','f.30r','f.30v','f.31r','f.31v','f.32r','f.32v','f.33r','f.33v','f.34r','f.34v','f.40r','f.40v','f.43v','f.44r','f.44v','f.45r','f.52r','f.52v','f.53r','f.53v','f.56r','f.56v','f.57r','f.57v']:
   s['B'+lbl.split('.')[-1]+'.jpg']=i['items'][0]['items'][0]['body']['id']
 for i in json.loads((cache/'B.json').read_text())['items']:
  lbl=list(i['label'].values())[0][0]
  region={'f.33r':'2250,2340,2480,1750','f.40v':'1280,3850,2140,1420','f.56v':'3380,2140,2250,2200'}.get(lbl)
  if region:s['B'+lbl.split('.')[-1]+'plate.jpg']=i['items'][0]['items'][0]['body']['service'][0]['@id']+'/'+region+'/980,/0/default.jpg'
 for i in codes:
  k=f'i{i}.html'
  page=html.unescape((cache/k).read_text())
  url=re.search('name="ZOOMIMAGE" content="(http[^"]+)"',page).group(1).replace('http:','https:')
  s[url.split('/')[-1]]=url
 run(s)
 assert (set(d)|set(s))==set(idx),set(d)|set(s)-set(idx)
 path=pathlib.Path('checked.json')
 if not path.exists(): path.write_text(json.dumps(idx,sort_keys=True,indent=1)+'\n')
 else:
  saved=json.loads(path.read_text())
  for k in sorted(idx):
   assert saved[k]['url']==idx[k]['url']
   if saved[k]['sha256']!=idx[k]['sha256']:print('changed, check source:',k)
if __name__=='__main__':main()

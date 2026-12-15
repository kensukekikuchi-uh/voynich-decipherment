"""Download public library manifests and specified plates. Images not redistributed."""
from pathlib import Path
import subprocess, concurrent.futures as cf, json, re, sys, os, hashlib
from PIL import Image
cache=Path(os.environ.get('MANUSCRIPT_CACHE','/tmp/voy_parallel'))
cache.mkdir(exist_ok=True,parents=True)
links={'V':'https://collections.library.yale.edu/manifests/2002046','E':'https://bl.digirati.io/iiif/ark:/81055/vdc_100058663072.0x000001','S':'https://bl.digirati.io/iiif/ark:/81055/vdc_100165172997.0x000001'}
def get(url,path):
 if path.exists() and path.stat().st_size>1000:return
 if not url.startswith(('https://collections.library.yale.edu/', 'https://bl.digirati.io/','https://dlcs.bl.digirati.io/')):raise Exception('Unexpected source')
 subprocess.run(['curl','--max-time','45','--retry','1','-sSfL','--output',str(path),url],check=True)
def manifest(k):
 path=cache/(k+'.json')
 get(links[k],path);return json.loads(path.read_text())['items']
def urls(k):
 items=manifest(k)
 for i in items:
  label=list(i['label'].values())[0][0];n=re.fullmatch(r'(?:f\.\s*)?(\d+)([rv])',label)
  if not n: continue
  fs=n[1]+n[2]
  body=i['items'][0]['items'][0]['body']
  bas=body['service'][0]['@id']
  url=bas+'/full/!900,1200/0/default.jpg' if k=='V' else body['id']
  yield (k+fs,url,bas,i['id'])
def run(item):
 key,url,bas,canvas=item
 file=cache/(key+'.jpg')
 try:
  get(url,file)
  a=Image.open(file);a.verify()
  print(key,a.size,flush=True)
  return dict(key=key,url=url,canvas=canvas,sha256=hashlib.sha256(file.read_bytes()).hexdigest())
 except Exception as e: print('FAILED',key,e,flush=True)
if __name__=='__main__':
 rng={'V':(33,40),'E':(34,40),'S':(36,41)}
 source=[r for k,(f,t) in rng.items() for r in urls(k) if f<=int(r[0][1:-1])<=t]
 with cf.ThreadPoolExecutor(max_workers=4) as pool:result=[x for x in pool.map(run,source) if x]
 Path('sources.json').write_text(json.dumps(result,indent=2))
 print('saved',len(result),'of',len(source))

from fetch import *
from PIL import Image
import concurrent.futures
rect={'100v':(177,646,692,2200,860),'89r':(161,2470,2340,2880,1280),'89r2':(161,5000,1530,2420,1380),'102v1a':(181,424,180,920,710),'102v1b':(181,1495,182,1184,935),'102v1c':(181,560,1795,1110,750),'100v11':(177,965,1420,1040,937),'101v':(178,537,74,1250,650),'99r':(174,633,1483,963,752),'89r2b':(161,4880,2530,2250,985)}
def work(key):
 i,*r=rect[key];d=json.loads((D.parent/'calendar'/'yale-manifest.json').read_text())
 row=d['items'][i]
 base=row['items'][0]['items'][0]['body']['id'].split('/full/full/0/')[0];assert base.startswith('https://collections.library.yale.edu/iiif/2/')
 url=base+'/'+','.join(map(str,r))+'/full/0/default.jpg';p=C/('jt-'+key+'.jpg')
 if not p.exists()and'--fetch'in sys.argv:
  v=subprocess.check_output(['curl','-fsSL','--max-filesize','24000000','--max-time','240',url])
  with p.open('xb')as f:f.write(v)
 with Image.open(p)as im:
  assert list(im.size)==r[2:]
  im.load()
  if '--preview'in sys.argv:
   im.thumbnail((1120,500));im.save(C/('jt-'+key+'-small.jpg'),quality=95)
 return {'url':url,'sha256':sha(p),'label':row['label'],'rect':r}
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3)as s:
  rows=dict(zip(rect,s.map(work,rect)))
 save(rows,'target.json')
 print({k:z['sha256'][:8]for k,z in rows.items()})

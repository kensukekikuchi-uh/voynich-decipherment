"""Yale source coordinates and verification. Images remain outside this folder."""
from pathlib import Path
import os,hashlib,json,sys
from PIL import Image
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent;D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
src={
 '43r':(1006158,'cf92565c8f400c987e59359d77c297fc52afc2f6996bd60e5421cbc1074a4bd2'),
 '43v':(1006159,'13c816595b0ec2ae3ed702ff1b17fe1b3756faec0dbc51ca95ca04873206c133'),
 '100r':(1006248,'6dcf72a0d7eac14da2232987c9cc1521e6d70c9f0f92d3eb39b55fc075520429'),
 '107r':(1006262,'eb97d7b784be55eaa92781031d3ccefc3e37f9eda41314a9ed996e711a041a58'),
 '107v':(1006263,'46316d4cb82f2ccdd1c8d414ee99ad60f72d6154c28b888d00c484245d75704c'),
 '112r':(1006268,'f59b3420ff3fdbe6f360c12993304a12b11acdef1a2978784efcd77541c0d9b3'),
 '114r':(1006272,'fc76cfcb2e6f8911b3928c59772c9c4eca7854dd2a260bec81972f78b883aa37')}
primary={
 'target':('43r',(946,1183,417,95),'188707081c496457adfb503c8f8d257d7f4e976de6c2810805ff9e1d7d4b1351'),
 'test':('112r',(715,830,360,105),'aff10e5477db183cd518c472e3d67a3686291829dccd6d47383e76c38b2d1870')}
clips={'43r.13':(946,1183,417,95),'43r.context':(299,1021,2019,327),
 '112r.11':(715,830,360,105),'112r.17':(232,1175,309,147),
 '107r.16':(1415,1080,309,147),'107v.31':(950,1930,800,230),
 '100r.12':(1340,1270,495,215),'114r.43':(337,2750,391,210)}
def url(p,xywh=None):return 'https://collections.library.yale.edu/iiif/2/%s/%s/full/0/default.jpg'%(src[p][0],','.join(map(str,xywh)) if xywh else 'full')
def get(p,h,candidates,u):
 f=next((k for k in candidates if k.is_file() and hashlib.sha256(k.read_bytes()).hexdigest()==h),candidates[0])
 if not f.is_file() and '--fetch' in sys.argv:
  f.write_bytes(urlopen(Request(u,headers={'User-Agent':'Yale MS 408 source comparison'}),timeout=120).read())
 assert hashlib.sha256(f.read_bytes()).hexdigest()==h,f
 im=Image.open(f);im.load();return im
def main():
 D.mkdir(exist_ok=True,parents=True);result={}
 for key,(p,box,h) in primary.items():
  u=url(p,box)
  im=get(p,h,[D/('r12-'+key+'-web.jpg')],u)
  assert im.size==tuple(box[2:])
  result[key]=dict(url=u,sha256=h,box=box,source='Yale IIIF direct region, JPEG')
 if '--regions-only' in sys.argv:print(result);return
 out=D/'r12-plates';out.mkdir(exist_ok=True,parents=True)
 for p,(code,h) in src.items():
  files=[D/('r12-'+p+'.jpg')]
  if 'MSS_CACHE' in os.environ:files += [Path(os.environ['MSS_CACHE'])/z/('f'+p+'.jpg') for z in ['raw','color']]
  page=get(p,h,files,url(p))
  result[p]=dict(url=url(p),sha256=h,dimensions=page.size,source='Yale full JPEG')
  for label,box in clips.items():
   if label.split('.')[0]!=p:continue
   x,y,w,height=box
   image=page.crop((x,y,x+w,y+height))
   image.save(out/(label+'.png'))
   result[label]=dict(source='Cropped from Yale full JPEG',page=p,box=box,
         dimensions=image.size,raw_rgb_sha=hashlib.sha256(image.convert('RGB').tobytes()).hexdigest())
 dst=H/'plates.json';dst.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
 print('Verified %s full plates and %s direct Yale regions; %s comparisons'%(len(src),len(primary),len(clips)))
 print(hashlib.sha256(dst.read_bytes()).hexdigest())
if __name__=='__main__':main()

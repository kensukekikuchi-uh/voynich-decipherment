"""Create a reference locator, not a distribution of scans. Run only on explicit local copies."""
from pathlib import Path
import hashlib,os,json,sys
def sha(name):
 return hashlib.sha256(Path(name).read_bytes()).hexdigest()
def build(base):
 d={}
 for n,t,p,box in [(36,'Secacul','8:t3.c3.5',[810,1615,1065,1710]),(38,'Acorus','10:t3.c1.30',[333,1616,518,1703]),(134,'Nenuphar','106:36',[870,1315,1143,1391])]:
  url='https://api.digitale-sammlungen.de/iiif/image/v2/bsb10147813_%05d/full/1500,/0/default.jpg'%n
  d[t]=dict(image=url,pb_lb=p,xyxy=box,sha256=sha(base/f'bsb{n}.jpg'))
 for f,n in [('f2r',1006078),('f2v',1006079),('f3r',1006080),('f42r',1006156),('f49r',1006170),('f99v',1006247),('f116v',1006277)]:
  d[f]=dict(image=f'https://collections.library.yale.edu/iiif/2/{n}/full/full/0/default.jpg',child=f'https://collections.library.yale.edu/catalog/2002046?child_oid={n}',sha256=sha(base/f'{n}.jpg'))
 d['f42r']['xyxy']=[340,510,1675,772]
 return d
if __name__=='__main__':print(json.dumps(build(Path(sys.argv[1])),indent=1))

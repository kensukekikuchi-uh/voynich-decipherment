"""Verify manual red-letter and text-status anchors on 13 leaves' sides."""
from pathlib import Path
import os,json,hashlib
B=Path(__file__).resolve().parent;C=Path(os.environ.get('ORDER_CACHE','/tmp/voy_ord'))
def source():
 rows={}
 for l in (B/'rubrics.txt').read_text().splitlines():
  if not l or l.startswith('#'):continue
  p,c,f,*ys=l.split()
  assert len(ys)>=int(f)
  rows.setdefault(p,[]).extend((int(y),c,i<int(f))for i,y in enumerate(ys))
 return rows
def scan():
 from PIL import Image
 import numpy as np
 marks=source();out={}
 for s in json.loads((B/'sources.json').read_text())['pages']:
  k=s['folio'];p=C/(k+'.jpg')
  assert hashlib.sha256(p.read_bytes()).hexdigest()==s['sha256']
  im=np.asarray(Image.open(p),np.int16);h,w=im.shape[:2];assert [w,h]==s['size']
  il,ir=(60,230) if k.endswith('r')else (130,305)
  r,g,b=im[:,il:ir].transpose(2,0,1);red=(r-g>50)&(r-b>47)&(r>100)
  r,g,b=im[:,ir+8:ir+216].transpose(2,0,1);dark=(r<162)&(g<138)&(r-g<51)
  ky=marks[k];assert sorted(ky)==ky
  def verify(y,c,present):
   band=slice(round((y-7)*h/1040),round((y+7)*h/1040))
   return [y,c,present,int(red[band].sum()),int(dark[band].sum())]
  out[k]=[verify(*q)for q in ky]
 return out
if __name__=='__main__':
 d=scan();(B/'regions.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
 for k,v in d.items():
  print(k,len(v),sum(z[2]for z in v),min(z[3]for z in v),min(z[4]for z in v if z[2]),max([z[4]for z in v if not z[2]]or [0]),[x for x in v if x[3]<100 or x[2]!=(x[4]>60)])

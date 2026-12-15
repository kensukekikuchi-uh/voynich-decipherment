"""Inspect witnesses if supplied externally. No model weights; no semantic inferences."""
import io,sys,json,os,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
from literal import get,R,K
def visual(out=None):
 photos=Path(os.environ.get('VM_YALE',K));res={}
 for tag,clip,src,oid,h in [
 ('example',[209,1968,1050,2070],'f114r',1006272,'fc76cfcb2e6f8911b3928c59772c9c4eca7854dd2a260bec81972f78b883aa37'),
 ('margin',[0,1700,935,2310],'f114r',1006272,'fc76cfcb2e6f8911b3928c59772c9c4eca7854dd2a260bec81972f78b883aa37'),
 ('initial',[167,357,752,626],'f105r',1006258,'0401750e6d83ed74cd4fea79f99c2aba5e2c8dcd90ed0f2641be81c7b722e82f')]:
  im=Image.open(io.BytesIO(get(photos/(src+'.jpg'),h))).crop(clip)
  res[tag]=dict(xyxy=clip,face=src,oid=oid,sha256=h)
  if out:im.save(out/(tag+'.png'))
 A=np.asarray(Image.open(K/'f71r.jpg').convert('RGB'))
 res['ring']=dict(center=[1280,1770],oid=1006202,face='f71r',radius=1176,clockwise_from_north=True,clockwise_degrees=[224,297])
 a=np.deg2rad(np.linspace(224,297,1460));r=(1176+74-np.arange(148))[:,None]
 x=1280+r*np.sin(a);y=1770-r*np.cos(a);piece=Image.fromarray(A[np.rint(y).astype(int),np.rint(x).astype(int)])
 if out:piece.save(out/'ring.png')
 return res
if __name__=='__main__':
 out=Path(sys.argv[1])if len(sys.argv)==2 else None
 if out:out.mkdir(exist_ok=True)
 print(json.dumps(visual(out),indent=2))


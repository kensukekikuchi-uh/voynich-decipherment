"""Describe photographic identity, not taxonomic similarity or a statistical test."""
from plates import *
import numpy as np,fitz
from scipy import ndimage,signal
def resize(im,w,h):
 return im.resize((w,h),Image.Resampling.LANCZOS)
def band(img):
 x=np.asarray(img.convert('L'),dtype=np.float64)
 return ndimage.gaussian_filter(x,.45)-ndimage.gaussian_filter(x,2.8)
def summed(m):return np.pad(m.cumsum(0).cumsum(1),((1,0),(1,0)))
def mass(m,h,w):return m[h:,w:]-m[:-h,w:]-m[h:,:-w]+m[:-h,:-w]
def align(src,ref,step=.015):
 # Equal resampling and range on the putative parent and its two neighboring sheets.
 # No handedness choices: original page or known quarter turn. 4 pixels to 1 for speed.
 t0=src.width/round(src.width/4);t1=src.height/round(src.height/4)
 x=band(resize(src,round(src.width/4),round(src.height/4)))
 xx=summed(x);sq=summed(x*x)
 best=(-1,None);already=set()
 for q in np.arange(.4,3.50,step):
  w,h=round(q*ref.width/t0),round(q*ref.height/t1)
  if (w,h)in already:continue
  if w>x.shape[1]or h>x.shape[0]:break
  already.add((w,h))
  r=band(resize(ref,w,h))
  r-=r.mean()
  ss=mass(sq,h,w)-mass(xx,h,w)**2/(h*w)
  t=signal.fftconvolve(x,r[::-1,::-1],mode='valid')/np.sqrt(np.maximum(ss,1)*np.sum(r*r))
  y0,x0=np.unravel_index(t.argmax(),t.shape)
  score=t[y0,x0]
  if score>best[0]:best=(score,[round(x0*t0),round(y0*t1),round(w*t0),round(h*t1)])
 return dict(correlation=round(float(best[0]),4),template_box_xywh_in_rotated_parent=best[1])
def proofset(g,ref,rotation,labs):
 out={}
 for lab in labs:
  p,r=plate(lab)
  im=Image.open(p)
  if rotation:im=im.transpose(Image.Transpose.ROTATE_270)
  r.update(align(im,ref));out[lab]=r
 return dict(source=g,template_wh=list(ref.size),parent_clockwise_deg=rotation,results=out)
def build():
 p=grab('mirror.pdf',bax);assert sha(p)=='1ae1a2dae7af8f463de8e5b94d8905028f1c555a6ea59c011c4e553375c12c4e'
 doc=fitz.open(p)
 assert [r[0]for r in doc[35].get_images()]==[326,327]
 def fig(i):return Image.open(io.BytesIO(doc.extract_image(i)['image']))
 out=dict(source_pdf=bax,sha256=sha(p),page=36,fig=20)
 out['left']=proofset(326,fig(326),90,['P88','P89','P90'])
 out['right']=proofset(327,fig(327),0,['L358','L359','L360'])
 m=json.loads(grab('princ-manifest.json',princ).read_text())
 out['princeton']={r['label']:r['value'] for r in m['metadata']if r['label']in ['Date','Call Number','Identifier']}
 out['princeton']['manifest_url']=princ
 out['Leiden_sequence']={f'L{i}':plate(f'L{i}')[1]for i in (355,356,357)}
 return out
def save(out,what):
 dest=D/what
 text=json.dumps(out,indent=1,sort_keys=True,ensure_ascii=False)+'\n'
 if '--make'in sys.argv:dest.write_text(text)
 else:assert text==dest.read_text(),what
if __name__=='__main__':
 out=build();save(out,'fig20.json')
 for k in ('left','right'):print(k,{lab:r['correlation']for lab,r in out[k]['results'].items()})

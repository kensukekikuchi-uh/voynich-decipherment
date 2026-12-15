"""Register the first illustration against all R19 carriers using only color and layout."""
import os,json,hashlib
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve
from PIL import Image
C,R,D=[Path(os.environ[x])for x in ['VM_ASC','VM_ROOT','VOY_MARG_DATA']]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def src(p,h):
 assert sha(p)==h,p
 return p
idx=R/'round19-linear-leaf/images.json'
bank=json.loads(src(idx,'d5bfe7afdc31d645dc17e973a43b0fd9e7faf7895a9615f4ad8e6cb4025bccd5').read_text())
source=Image.open(src(C/'50fig1.jpg','b5cb74fedd49b7ed23548ed8a96726857b5bb296b53b3fee4aaeb9eba887ab48'))
def feature(pic):
 a=np.asarray(pic.convert('RGB'),dtype=float)
 u=(a[:,:,2]-a[:,:,0])/(a.mean(2)+35.)
 return gaussian_filter(np.maximum(u,0.),1.25)
def integrate(a):
 return np.pad(a.cumsum(0).cumsum(1),((1,0),(1,0)))
def sums(a,h,w):
 return a[h:,w:]+a[:-h,:-w]-a[h:,:-w]-a[:-h,w:]
def correlate(ref,tests,which,source_width):
 step=2
 with Image.open(ref)as a:
  w,h=a.size;a=a.resize((source_width,round(h*source_width/w)),Image.Resampling.LANCZOS)
  x=feature(a);q=integrate(x*x)
 best=[]
 for s,t in tests:
  u,v=t.shape
  z=fftconvolve(x,t[::-1,::-1],'valid')/np.sqrt(np.maximum(sums(q,u,v),.001*u*v)*np.square(t).sum())
  j,i=np.unravel_index(z.argmax(),z.shape)
  best.append((round(float(z[j,i]),7),round(s,5),int(i),int(j),v,u))
 score,s,i,j,v,u=max(best)
 return dict(face=which,score=score,scale=s,box=[i,j,i+v,j+u],original_size=[w,h])
def main():
 # Upper plate only, avoiding the bottom English and most of the writing at left.
 box=[185,19,610,312]
 source_width=282;needle=source.crop(box)
 tests=[(s,feature(needle.resize(tuple(round(y*s)for y in needle.size),Image.Resampling.LANCZOS)))for s in np.arange(.20,.521,.02)]
 ranking=[]
 for which,v in bank.items():
  p=src(D/'m19imgs'/(which+'.jpg'),v['sha256'])
  ranking.append(correlate(p,tests,which,source_width))
 ranking.sort(key=lambda z:-z['score'])
 print([(x['face'],x['score'],x['box'])for x in ranking[:5]])
 result=dict(source_box=box,reference_width=source_width,ranking=ranking)
 Path('ranking.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main()

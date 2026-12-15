"""Locate the published pictures; measure image correspondence only, not decipherment."""
from pathlib import Path
import os,sys,re,json,hashlib,subprocess,math
import fitz,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve
D=Path(__file__).resolve().parent
C=Path(os.environ.get('GLAD_CACHE','/tmp/voy_rv/glad'))
PRI=D.parent.parent/'voy_marginal'/'m19imgs'
PDF='6883d72d1bc2fc7945d960e217a3142f73ccedb59e50c3c47bc7ac9b4245d764'
RGP='https://www.researchgate.net/profile/Alisa-Gladyseva/publication/381743668_The_Doorway_to_Deciphering_Methodology_and_Analysis_of_Successful_Decoding_Results_in_the_Voynich_Manuscript/links/673cca4a88177c79e835fa09/The-Doorway-to-Deciphering-Methodology-and-Analysis-of-Successful-Decoding-Results-in-the-Voynich-Manuscript.pdf'
R=Image.Resampling.LANCZOS
sha=lambda x:hashlib.sha256(x).hexdigest()
sources={
 '2r':('1006078','full','826533a0760798acf5a4caa01ac29fe95eb1ed13a9fb26ac82900a8aea11d53f'),
 '2v':('1006079','full','ae2e9591c75389fe093e7f35d5c670781d196c253d472030dd4a1d1c86ae1cb7'),
 '4v':('1006083','full','afec0f17556cb8cec1f1bc529ba4b572fc32363702091bacda4c7c1e0ebf37bc'),
 '13v':('1006099','full','79ac3ff85ed178229cd4bafc6332c606684dd0eba37221758a7ec430c86544f0'),
 '30r':('1006132','555,','f09e07842acd9491d6a7ce3a146f114172f4118d306a15fd85291d57186b5825'),
 '32r':('1006136','full','fd6f925e17822b61b6339a768dff769f29b132ed6cb0ccb7efee616a1d4db26b')
}
def lock(file):
 for line in (D/file).read_text().splitlines():
  digest,path=line.split('  ',1)
  assert sha((D/path).read_bytes())==digest,path
def fetch(name,url,checksum,old=None):
 path=next((q for q in (C/name,old)if q is not None and q.is_file() and sha(q.read_bytes())==checksum),None)
 if path:return path
 if '--fetch' not in sys.argv:raise FileNotFoundError(name)
 b=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','180',url])
 assert sha(b)==checksum,(name,sha(b));C.mkdir(parents=True,exist_ok=True)
 path=C/name
 with path.open('xb')as f:f.write(b)
 return path
def sourcefig(n,page):
 item,size,h=sources[page]
 return fetch(n,f'https://collections.library.yale.edu/iiif/2/{item}/full/{size}/0/default.jpg',h,PRI/n)
def contrast(i):
 x=np.asarray(i.convert('L'),np.float32)
 return x-gaussian_filter(x,3.0)
def integral(x):
 y=np.zeros((x.shape[0]+1,x.shape[1]+1),np.float64)
 y[1:,1:]=x.cumsum(0,dtype=np.float64).cumsum(1)
 return y
def area(i,h,w):return i[h:,w:]+i[:-h,:-w]-i[:-h,w:]-i[h:,:-w]
def scan(needle,x,S,Q):
 raw=[];xW,xH=x.shape[1],x.shape[0]
 for n in range(-28,8):
  z=2**(n/12);w,h=[round(y*z)for y in needle.size]
  if w<13 or h<10 or w>0.4*xW or h>0.2*xH:continue
  t=contrast(needle.resize((w,h),R));t-=t.mean()
  a=area(S,h,w);v=np.maximum(area(Q,h,w)-a*a/(w*h),25.)
  zz=fftconvolve(x,t[::-1,::-1],mode='valid')/np.sqrt(v*float(np.square(t).sum()))
  for j in range(3):
   y0,x0=np.unravel_index(np.argmax(zz,axis=None),zz.shape)
   raw.append((float(zz[y0,x0]),int(x0),int(y0),int(w),int(h),n))
   zz[max(0,y0-h//2):y0+max(2,h//2),max(0,x0-w//2):x0+max(2,w//2)]=-10.
 raw.sort(reverse=True);best=raw[0]
 outside=[p for p in raw[1:] if abs(p[1]+p[3]/2-best[1]-best[3]/2)>min(p[3],best[3])*.45 or abs(p[2]+p[4]/2-best[2]-best[4]/2)>min(p[4],best[4])*.40]
 return [best,outside[0]]
def main():
 lock('LOCK')
 figs=json.loads((D/'figs.json').read_text())
 plates={}
 for p in sources:
  with Image.open(sourcefig('f'+p+'.jpg',p))as a:
   a.load();w,h=a.size;g=a.resize((555,round(555*h/w)),R);x=contrast(g)
  plates[p]=(x,integral(x),integral(x*x),w,h)
 result={}
 with fitz.open(fetch('g.pdf',RGP,PDF))as d:
  for j,jd in figs.items():
   pic=fitz.Pixmap(d,jd['xr'])
   t=Image.frombytes('RGB',[pic.width,pic.height],pic.samples)
   if 'trim' in jd:t=t.crop(jd['trim'])
   scores={}
   for p,(x,S,Q,w,h)in plates.items():
    picks=[]
    for score,b,c,tw,th,si in scan(t,x,S,Q):
     picks.append(dict(score=round(score,6),rect=[round(b*w/555),round(c*h/x.shape[0]),round((b+tw)*w/555),round((c+th)*h/x.shape[0])],scaled=[b,c,tw,th],pow2=si))
    scores[p]=picks
   ranked=sorted([(k,z)for k,l in scores.items()for z in l],key=lambda q:-q[1]['score'])
   (p,a),(_,b)=ranked[:2];ok=p==jd['page']and a['score']>=.72 and a['score']-b['score']>=.09
   result[j]=dict(expected=jd['page'],selected=p,pass_rule=ok,ranked=ranked)
   print(j,jd['page'],p,a['score'],b['score'],ok,a['rect'],flush=True)
 return result
if __name__=='__main__':
 rec=main();f=D/'positions.json';s=json.dumps(rec,indent=1)+'\n'
 if '--record'in sys.argv:
  with f.open('x')as fw:fw.write(s)
 else:assert f.read_text()==s
 print(sha(s.encode()))

"""Geometry sources and registration. Input image bytes/coordinates never executed."""
from pathlib import Path
import hashlib,io,csv,json,math,os,sys,zipfile,collections,statistics
import numpy as np
from scipy.ndimage import distance_transform_edt, label
from PIL import Image
HERE=Path(__file__).resolve().parent
D=Path(os.environ.get('VM_ROOT',HERE.parent))
INK=Path(os.environ['VM_INK'])
K=D/'round6-kt-choice'
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha((K/'SHA256SUMS').read_bytes())=='ccc01371f6f898e5c35adc495dcbae228a7696d33dc81be699a9e3c1ad660050'
sys.path.insert(0,str(K))
import localized as L
M=INK/'glyph.zip'
assert sha(M.read_bytes())=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
TRAIN={'B2':'f75v','S3':'f103r'}
DONOR={'B2':'f75v.7.10','S3':'f103r.5.4'}
HOLD={x['site']for x in json.loads((K/'registered.json').read_text())['test']}
PAGES={'f75r','f75v','f76r','f76v','f77v','f78v','f79r','f79v','f80r','f81r','f81v','f82r','f82v','f83r','f83v','f84r'}|{f'f{n}{s}'for n in [103,104,105,106,107,108,111,112,113,114,115,116]for s in 'rv'if(n,s)!=(116,'v')}
def sites(training):
 a=L.series('ZL')
 ret={}
 for tag in ('B2','S3'):
  for o in a[tag]:
   w=L.text(o);p,n,i=o.loc.split('.')
   key=f'{p}.{n}.w{i}';j=o.masked.index('_');code=w[j-1:j+1]
   if (p==TRAIN[tag])!=training:continue
   if training and code!='ot':continue
   if o.loc in HOLD:continue
   ret[key]={'site':o.loc,'group':tag,'leaf':o.leaf,'page':p,'word':w,'j':j,'code':code,'cell':[*o.cell,w[:j-1]+'__'+w[j+1:]]}
 return ret
def sources(training):
 selected=sites(training)
 with zipfile.ZipFile(M)as z:
  def table(t):return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+t+'.tsv'),encoding='utf8'),delimiter='\t')
  refs={u['image']:u for u in table('pages')if u['image']in PAGES}
  words={u['word_id']:u for u in table('words')if u['word_id']in selected}
  for pg in sorted(set(r['page']for r in selected.values())):
   q=[(k,r)for k,r in selected.items()if r['page']==pg]
   if pg not in PAGES:
    for _,r in q:yield dict(r,reject='outsidePages'),None
    continue
   rawf=INK/'raw'/(pg+'.jpg');assert sha(rawf.read_bytes())==refs[pg]['sha256']
   raw=np.array(Image.open(rawf).convert('L'))
   with np.load(io.BytesIO(z.read('glyph-map/masks/'+pg+'.npz')),allow_pickle=False)as f:
    m={k:f[k] for k in ['x','y','letter','word','words']}
   ix={w:i for i,w in enumerate(m.pop('words'))}
   assert np.all(np.diff(m['word'])>=0)
   for k,r in q:
    j=r['j'];u=words.get(k)
    if not u or k not in ix or u['image']!=pg or u['reading'].replace(' ','').replace('+','')!=r['word']:
     yield dict(r,reject='unplacedOrDifferent'),None;continue
    a,b=np.searchsorted(m['word'],[ix[k],ix[k]+1])
    ids=m['letter'][a:b]
    def part(t):
     choose=ids==t
     return np.array([m['x'][a:b][choose],m['y'][a:b][choose]],dtype=int)
    x=part(j);p=part(j-1)
    if x.shape[1]<200 or p.shape[1]<90:
     yield dict(r,reject='sparseMask'),None;continue
    r.update(url=refs[pg]['iiif_image'],sha=refs[pg]['sha256'],trust=u['trust'])
    yield r,(x,p,raw)
class Unclear(ValueError):pass
def register(x):
 # Locate the two upright strokes below the cross-bar (not relying on the width of the top loops).
 xl,yl=x.min(1);xu,yu=x.max(1);w,h=xu-xl+1,yu-yl+1
 if not (18<=w<=99 and 32<=h<=122):raise Unclear('outOfRange')
 z=np.zeros((h,w),bool);z[x[1]-yl,x[0]-xl]=1
 r=[]
 for y in range(round(.44*h),round(.82*h)):
  pts=np.flatnonzero(np.diff(np.r_[0,z[y],0]))
  runs=sorted([(j-i,.5*(i+j-1)) for i,j in zip(pts[::2],pts[1::2])if 3<=j-i<=14],reverse=True)
  if len(runs)<2:continue
  (l,a),(v,b)=sorted(runs[:2],key=lambda q:q[1])
  if 10<=b-a<=33:r.append([y,a,b,l,v])
 if len(r)<8:raise Unclear('uprights')
 t=np.array(r);Y,X,R,W,V=t.T
 slope=np.clip(np.polyfit(Y,X,1)[0],-.50,.25);g=float(np.median(R-X))
 inter=np.median(X-slope*Y)
 use=(np.abs(X-(inter+slope*Y))<3.5)&(np.abs((R-X)-g)<5)
 if use.sum()<8:raise Unclear('uprightScatter')
 Y,X,R,W,V=t[use].T
 slope=np.clip(np.polyfit(Y,X,1)[0],-.50,.25)
 inter=np.median(X-slope*Y)
 g=np.median(R-X);pen=np.median(W)
 if not .15<=pen/g<=.65:raise Unclear('pen')
 # Center of contiguous ink crossing between fitted stems. Avoid the two top arches.
 values=[]
 for y in range(round(.13*h),round(.57*h)):
  a=inter+slope*y;aa=int(round(a+.25*g));bb=int(round(a+.75*g))+1
  if aa<0 or bb>w or bb<=aa:continue
  values.append((y,z[y,aa:bb].mean()))
 if len(values)<3:raise Unclear('bridgeRange')
 y,s=map(np.asarray,zip(*values));u=np.convolve(s,[.25,.5,.25],mode='same')
 if max(u)<.72:raise Unclear('bridgeInk')
 winners=np.flatnonzero(u>=max(u)-.07)
 best=winners[np.argmin(abs(y[winners]-.36*h))]
 sel=(abs(y-y[best])<=.7*pen)&(u>=.50)
 if sel.sum()<2:raise Unclear('bridgeThin')
 yc=float(np.average(y[sel],weights=u[sel]));xc=float(inter+yc*slope)
 if not .17*h<=yc<=.55*h or xc<-.1*w or xc+g>=w:raise Unclear('bridgeLocality')
 return np.array([xl+xc,yl+yc,g,slope,pen],dtype=float)
def local(x,A):
 a,b,g,m,p=A
 return np.array([(x[0]-a-m*(x[1]-b))/g,(x[1]-b)/g])
def globalxy(x,A):
 a,b,g,m,p=A
 return np.array([a+g*(x[0]+m*x[1]),b+g*x[1]])
def calibration():
 stats=collections.Counter();templates={}
 for s,z in sources(True):
  if z is None:stats[s['reject']]+=1;continue
  x,p,raw=z
  try:A=register(x)
  except Unclear as e:stats[str(e)]+=1;continue
  norm=local(x,A);bx,by=norm
  useful=(bx<-.20)&(bx>-1.55)&(by<.22)&(by>-1.55)
  print(s['site'],A.round(2),useful.sum(),(norm[:,useful].min(1) if useful.any()else np.zeros(2)).round(2),flush=True)
  stats['usable']+=1
  if s['site']==DONOR[s['group']]:templates[s['group']]=(s,x,p,raw,A)
 print(stats)
 assert len(templates)==2
 return templates
if __name__=='__main__':calibration()


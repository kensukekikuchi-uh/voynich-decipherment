"""Primary circle pair: signs predicted after matching only A and D. No equation of variant numeral gauges assumed."""
from fetch import path,sha,Image,json,Path
from math import factorial
import numpy as np
from scipy.ndimage import map_coordinates
def emit(p,x):
 p=Path(p)
 d=json.dumps(x,sort_keys=True,ensure_ascii=False,indent=1)+'\n'
 if p.exists():assert p.read_text()==d,p
 else:p.write_text(d)
def solutions(n,anchors):
 return [(phase,d) for phase in range(n) for d in (-1,1) if all((phase+d*i-j)%n==0 for i,j in anchors)]
def control(reference,observed):
 n=len(reference)
 assert n==len(observed)==len(set(reference))==len(set(observed)) and set(reference)==set(observed)
 locked=[0,3]
 a=solutions(n,[(i,observed.index(reference[i])) for i in locked])
 out=dict(n=n,tried=2*n,locked=locked,possible=a,evaluable=n-len(locked))
 if len(a)==1:
  p,d=a[0];out['match']=sum(reference[i]==observed[(p+d*i)%n] for i in range(n) if i not in locked)
  out.update(expected=1,pAll=1./factorial(n-len(locked)))
 return out
def compare():
 # Manual clockwise from the radial stroke around noon, starting with its clockwise (eastern) cell.
 # Letter distinctions normalized: i/j and u/v are single slots. Do not interpret red values as a common key.
 rows={'306r':'ABCDEFGHIKLMNOPQRSTVXYZ','306vTop':'ABCDEFGHIKLMNOPQRSTVXYZ','306vBottom':'ABCDEFGHIKLMNOPQRSTVXYZ'}
 ref=rows['306r'];out={'readings':rows,'results':{}}
 for k in ['306vTop','306vBottom']:
  obs=rows[k];ix=[i for i in range(len(obs)) if i not in (0,3)];neg=list(obs)
  for i,j in zip(ix,ix[1:]+ix[:1]):neg[i]=obs[j]
  out['results'][k]=dict(real=control(ref,obs),derangement=control(ref,''.join(neg)))
 emit('controls.json',out)
 return out
def inspect():
 # Optional audit only: images stay local. 306r, 306v upper and lower, clockwise, inner and outer cells.
 images=[];sd=json.load(open('sources.json'))
 for t,x,y,a,b in [('fr306r',358,327,92,200),('fr306v',411,324,91,197),('fr306v',429,726,93,196)]:
  fn=path(t+'h');assert sha(fn)==sd[t+'h']['sha256']
  im=Image.open(fn).convert('RGB');fac=im.width/800
  inc=np.linspace(-np.pi/36,2*np.pi-np.pi/36,1740)
  r=np.linspace(b,a,216)[:,None]
  xx=fac*(x+r*np.sin(inc));yy=fac*(y-r*np.cos(inc))
  so=np.asarray(im)
  images.append(np.stack([map_coordinates(so[:,:,j],[yy,xx],order=1) for j in range(3)],axis=-1))
 return Image.fromarray(np.concatenate(images,axis=0))
if __name__=='__main__':print(compare())

"""Conditional spelling test between yX and X, fixing the entire residual spelling X."""
import numpy as np
from math import comb
from ycheck import *
def cell_test(S,mark,base='',body='any',record=False):
 keys=defaultdict(lambda:[0,0,0,0])
 for r in S:
  if r.word.startswith(mark):x=r.word[len(mark):];right=False
  elif r.word.startswith(base):x=r.word[len(base):];right=True
  else:continue
  if len(x)<2 or x.startswith(mark) or (base and x.startswith(base)):continue
  if body=='bench' and not x.startswith(('ch','sh')):continue
  if body=='not_bench' and x.startswith(('ch','sh')):continue
  if body=='gallows' and not x.startswith(('k','t','p','f')):continue
  keys[r.leaf,r.page,r.hand,x][(0 if r.initial else 2)+right]+=1
 # A table [a,b;c,d] = line-head marker, line-head other; interior marker, interior other, X fixed.
 dist=np.ones(1);under=0.;Y=0;X=0;O=0;E=0;T=0;L=defaultdict(lambda:np.zeros(3));allcells=[];total=np.zeros(4,int)
 for (leaf,p,h,x),(a,b,c,d) in keys.items():
  m=a+b;k=a+c;n=a+b+c+d
  if m==0 or m==n or k==0 or k==n:continue
  T+=1;total+=np.array([a,b,c,d]);O+=a;E+=m*k/n
  num=a*d/n;den=b*c/n;Y+=num;X+=den
  # Exact conditional distribution assuming exchangeability inside the 2x2 cell.
  dist=np.convolve(dist,np.array([comb(k,t)*comb(n-k,m-t)/comb(n,m) for t in range(min(m,k)+1)]))
  L[leaf]+=np.array([a-m*k/n,num,den])
  if record:allcells.append([p,h,x,a,b,c,d])
 if not T:return None
 assert abs(sum(dist)-1)<1e-9 and abs(sum(np.arange(len(dist))*dist)-E)<1e-9
 A=np.array(list(L.values()));m=len(A);rng=np.random.default_rng(145034)
 B=19999
 flips=(rng.integers(0,2,(B,m))*2-1)*A[:,0]
 porth=(1+int(sum(flips.sum(axis=1)>=O-E-1e-9)))/(B+1)
 p2=(1+int(sum(abs(flips.sum(axis=1))>=abs(O-E)-1e-9)))/(B+1)
 Bsum=A[rng.integers(m,size=(B,m))].sum(axis=1)
 positive=Bsum[:,2]>0
 ratios=np.where(positive,Bsum[:,1]/np.maximum(Bsum[:,2],1e-14),np.inf)
 limits=np.quantile(ratios,[.025,.975],method='inverted_cdf')
 result=dict(cells=T,leaves=m,totals=total.tolist(),MH_OR=round(Y/X,4) if X else None,expected=round(E,4),observed=O,
   exact_p_ge=float(dist[O:].sum()),exact_p_le=float(dist[:O+1].sum()),leaf_plus=porth,leaf_two_sided=p2,leaf_ratio95=[round(v,5) if np.isfinite(v) else None for v in limits],
   leaves_up=int(sum(A[:,0]>1e-9)),leaves_down=int(sum(A[:,0]<-1e-9)))
 if record:result['informative_strata']=allcells
 return result
def run():
 D={}
 for v in FILES:
  y,q,o,d=NATIVE.get(v,('y','q','o','d'));S=sample(v);Z={}
  for m,b in [(y,''),(q,''),(d,''),(o,''),(y,d),(y,o)]:
   for g in (['any','bench','not_bench','gallows'] if v not in NATIVE else ['any']):
    key=m+'X_vs_'+b+'X_'+g
    Z[key]=cell_test(S,m,b,g,v=='ZL' and m==y and b=='' and g=='any')
  for zz,kw in [('strict',dict(strict=True,space='reject',edge=True)),('split',dict(space='split')),('second',dict(position='second')),('drawing',dict(position='drawing'))]:
   s=sample(v,**kw)
   Z[zz]=cell_test(s,y)
  D[v]=Z
  for k,z in Z.items():
   if z and ('_any' in k or k.startswith(y+'X_vs_X') or k in ['second','drawing','strict']):
    print(v,k,z['cells'],z['leaves'],z['totals'],z['MH_OR'],z['leaf_ratio95'],'p2:',z['leaf_two_sided'],'exact_ge:',round(z['exact_p_ge'],8),flush=True)
 (BASE/'variants.json').write_text(json.dumps(D,indent=2))
if __name__=='__main__':run()

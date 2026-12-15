"""Does the published alignment distinguish close daylengths on the same panel?"""
from study import *
def scan(z,group):
 g=z[group];si=z['sign'];k=z['k'];h=z['day']
 y=residual(g,h);dy=np.linalg.norm(y)
 feats=['ordinal','length','synthetic']
 centered_X=np.asarray([residual(g,z[name])for name in feats])
 xnew=unit(centered_X)
 obs=xnew@(y/dy)
 shifts=[]
 for a in (1,-1):
  for t in range(30):
   shifted=hours((si-1)*30+((k-1)*a+t)%30+0.5)
   shifts.append(xnew@unit(residual(g,shifted)))
 assert np.allclose(np.array(shifts)[0],obs)
 # Sample independent rotations and reversals of each sequence, preserving
 # the retained k order. Equivalently rotate the centered h instead of each x.
 ids=[np.flatnonzero(g==j)for j in np.unique(g)]
 n=19999;rng=np.random.default_rng(seed)
 H=np.zeros((n,len(g)))
 for ix in ids:
  J=len(ix);offset=rng.integers(J,size=(n,1));dr=2*rng.integers(2,size=(n,1))-1
  H[:,ix]=y[ix][(offset+dr*np.arange(J)[None,:])%J]
 assert np.max(np.abs(np.linalg.norm(H,axis=1)-dy))<1e-6
 vals=H@xnew.T/dy
 out={}
 for j,f in enumerate(feats):
  upper=(1+np.sum(vals[:,j]>=obs[j]-tol))/(n+1)
  out[f]=dict(within_r=obs[j],one_side=upper,four_contrasts_upper=min(1.,4*upper),rotation=rank(np.asarray(shifts)[:,j]),rotations=np.asarray(shifts)[:,j],n=n,strata=len(ids),n_rows=len(g))
 if group=='ring':
  # For a null array x' from the inverse rotation, sum x' y equals sum x y'.
  # After superposing b*y, the changed norm follows from this same dot product.
  b=np.dot(centered(agg(z,'ordinal','sign')),centered(DIS))/np.sum(centered(DIS)**2)
  assert b>0
  ix=np.linalg.norm(centered_X[0]);prod=vals[:2000,0]*ix*dy
  cor=(prod+b*dy**2)/(dy*np.sqrt(ix**2+(b*dy)**2+2*b*prod))
  q=np.quantile(vals[:,0],.9875)
  out['planted_ordinal']=dict(slope_mean_neg_A1Z26_per_h=b,n=2000,q9875_null=q,reject_fraction=np.mean(cor>=q),median_r=np.median(cor))
 return out
def run_within(d):
 return {k:{g:scan(rows(d,v),g)for g in ['sign','ring']}for k,v in [('primary',False),('sensitivity',True)]}
if __name__=='__main__':
 q=json.loads(Path('quantities.json').read_text());ans=run_within(q)
 for k,a in ans.items():
  for g,z in a.items():
   print(k,g,clean([(f,v['within_r'],v['one_side'],v['rotation']['better'])for f,v in z.items()if 'within_r'in v]))
   if 'planted_ordinal'in z:print(clean(z['planted_ordinal']))
 write('order.json',ans)

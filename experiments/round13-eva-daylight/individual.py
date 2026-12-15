"""Supplementary individual-to-individual fit; not the author's decoder."""
from study import *
def model(z,f,group):
 x,y,si=z[f],z['day'],z['sign']
 pred=np.zeros_like(y);ref=np.zeros_like(y);detail={}
 for i in np.unique(z[group]):
  test=z[group]==i
  trash=np.unique(si[test]);keep=~np.isin(si,trash)
  assert not np.any(keep&test)
  a,b=x[keep],y[keep]
  slope=np.sum(centered(a)*centered(b))/np.sum(centered(a)**2)
  intercept=b.mean()-slope*a.mean()
  pred[test]=intercept+slope*x[test];ref[test]=b.mean()
  detail[i]=dict(held=trash,n=test.sum(),train=keep.sum(),slope=slope,intercept=intercept,mae=np.abs(y[test]-pred[test]).mean(),baseline=np.abs(y[test]-ref[test]).mean())
 def score(a):
  k=z['degree'];dev=np.abs(Y[None,:]-a[:,None]);pick=dev<=np.min(dev,axis=1,keepdims=True)+tol
  assert np.all(pick.sum(1)>=2)
  return dict(mae=np.mean(np.abs(y-a)),rmse=np.sqrt(np.mean((y-a)**2)),n=len(y),outside=np.sum((a>max(Y))|(a<min(Y))),degree=np.sum(pick[np.arange(len(y)),k]),sign=np.sum(pick.reshape(len(y),12,30).any(-1)[np.arange(len(y)),k//30]))
 return dict(heldout=score(pred),mean=score(ref),by_fold=detail)
def audit_individual(q):
 return {name:{g:{f:model(rows(q,sens),f,g)for f in ['ordinal','length','synthetic']}for g in ['sheet','season']}for name,sens in [('primary',False),('sensitivity',True)]}
if __name__=='__main__':
 q=json.loads(Path('quantities.json').read_text());d=audit_individual(q)
 for key,a in d.items():
  for g,tests in a.items():
   print(key,g,'mean',clean(tests['ordinal']['mean']))
   for f,v in tests.items():print(' ',f,clean(v['heldout']))
 write('individual.json',d)

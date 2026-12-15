"""Recompute the locked association and off-sheet/season prediction tests."""
import os
for env in ('OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS'):os.environ[env]='1'
from extract import *
seed=269913
tol=1e-9
A=(np.arange(10)-1)*30+15
DIS=hours(A)
annual=np.arange(360)+.5
mirror=(179-np.arange(360))%360
Y=hours(annual)
assert np.allclose(Y,Y[mirror])
def centered(x):return x-np.mean(x,axis=-1,keepdims=True)
def unit(x):
 y=centered(np.asarray(x,float));v=np.sqrt(np.sum(y*y,axis=-1,keepdims=True));assert np.all(v>1e-12)
 return y/v
def r(x,y):return unit(x)@unit(y)
def means(g,x):
 return np.bincount(g,weights=x)/np.bincount(g)
def residual(g,x):return x-means(g,x)[g]
def rank(array):
 f=np.asarray(array)
 return {'observed':f[0],'count':len(f),'better':int(np.sum(f>f[0]+tol)),'ties_including_observed':int(np.sum(np.abs(f-f[0])<=tol)),'maximum':np.max(f)}
def phases():
 return np.asarray([hours(a*A+30*i)for a in [1,-1]for i in range(12)])
def association(x):
 alternatives=unit(phases())@unit(x)
 return dict(season=rank(alternatives),r_by_orientation=alternatives,r_binding_order=r(x,np.arange(10)))
def alphabet(mat):
 # Assign the same A1Z26 integer to every appearance of a letter. All 26
 # integers are reassigned, including to letters not actually used.
 w=mat/mat.sum(1,keepdims=True)
 orig=-w@np.arange(1,27);dirs=unit(phases()).T
 obs=unit(orig)@dirs
 rng=np.random.default_rng(seed)
 n=100000;j=0;k=0;u=0
 for i in range(20):
  v=rng.permuted(np.tile(np.arange(1,27),(n//20,1)),axis=1)
  score=unit(-v@w.T)@dirs
  j+=np.count_nonzero(score[:,0]>=obs[0]-tol)
  u+=np.count_nonzero(score.max(1)>=obs[0]-tol)
  k+=np.count_nonzero(score.max(1)>=max(obs)-tol)
 return dict(n=n,seed=seed,obs=obs[0],p_fixed=(1+j)/(n+1),p_allow_null_rotations=(1+u)/(n+1),p_max_v_max=(1+k)/(n+1),hits=[j,u,k])
def rows(d,sensitivity):
 get=np.array(d['rows'],int)
 mask=get[:,4]>0 if sensitivity else get[:,-1]==1
 pi,si,k,ring,m,total,primary=get[mask].T
 key=(si-1)*30+k-1
 phi=key%360;qu=np.array(sheets)[pi]-10;seas=(si-1)%12//3
 h=Y[phi]
 assert len(np.unique(phi))==len(phi) and len(np.unique(ring))==len(d['ring_id'])
 assert all(np.all(np.diff(k[ring==v])>0)for v in np.unique(ring))
 assert np.all(np.bincount(ring)>1)
 hist=np.array(d['letter_histograms']['sensitivity'if sensitivity else'primary'])
 assert np.all(hist@np.arange(1,27)==np.bincount(si,weights=total))
 assert np.all(hist.sum(1)==np.bincount(si,weights=m))
 return dict(ordinal=-total/m,length=m.astype(float),synthetic=-np.round((24-h)*6)/6,weight=m,sign=si,panel=pi,k=k,ring=ring,day=h,degree=phi,sheet=qu,season=seas,hist=hist)
def agg(z,feature,group):
 g=z[group];x=z[feature]
 if feature=='ordinal':return means(g,x*z['weight'])/means(g,z['weight'])
 return means(g,x)
def predict(z,feature,split):
 g=z[split];si=z['sign'];x=z[feature];av=agg(z,feature,'sign')
 pred=np.empty(len(x));base=np.empty(len(x));test={}
 ts=[];bs=[];ss=[];ns=[]
 for i in np.unique(g):
  idx=g==i
  ids=np.unique(si[idx]);train=np.setdiff1d(np.arange(10),ids)
  assert len(train)>=2 and not np.intersect1d(train,ids).size
  a,b=av[train],DIS[train]
  # Cross-fit against only training signs. No card order or identifier as
  # a predictor in this map. Negative slopes remain as-is even when contrary
  # to expectations; all prediction errors retained.
  W=np.sum(centered(a)*centered(b))/np.sum(centered(a)**2)
  c=b.mean()-W*a.mean()
  pred[idx]=x[idx]*W+c
  base[idx]=b.mean()
  test[i]=dict(train=train,held=ids,scale=W,intercept=c,n=idx.sum(),mae=np.mean(np.abs(pred[idx]-z['day'][idx])),mae_mean=np.mean(np.abs(base[idx]-z['day'][idx])))
  for ii in ids:
   k=idx&(si==ii)
   forecast=W*np.average(x[k],weights=z['weight'][k] if feature=='ordinal'else None)+c
   ts.append(forecast);ss.append(np.mean(z['day'][k]));bs.append(b.mean());ns.append([i,ii])
 def metric(q,y):
  e=np.asarray(q)-np.asarray(y)
  return dict(mae=np.mean(np.abs(e)),rmse=np.sqrt(np.mean(e*e)))
 def full(q):
  a=metric(q,z['day'])
  # Search ALL 360 days, not the known sign. Two mirror solutions are
  # indistinguishable by daylight; also allow any numeric ties.
  delta=np.abs(q[:,None]-Y[None,:]);ties=delta<=delta.min(1,keepdims=True)+tol
  assert np.all(ties.sum(1)>=2)
  n=len(q)
  win=ties[np.arange(n),z['degree']]
  sign=(ties.reshape(n,12,30).any(-1))[np.arange(n),z['degree']//30]
  a.update(n=n,hit_degree=int(win.sum()),hit_sign=int(sign.sum()),strict_unique_degree=int(np.sum(win&(ties.sum(1)==1))),out_of_physical_range=int(np.sum((q>max(Y))|(q<min(Y)))))
  return a
 return dict(by_fold=test,test=full(pred),reference=full(base),sign_subset=dict(fold_and_sign=ns,hour_prediction=ts,hour_truth=ss,mae_rmse=metric(ts,ss),base_mae_rmse=metric(bs,ss)))
def section(z):
 pi=z['panel'];sh=np.asarray(sheets)-10
 ph=means(pi,z['day'])
 out={'n':len(z['k']),'n_sign':np.bincount(z['sign']),'h_sign_center':DIS,
      'h_sign_observed':means(z['sign'],z['day']),'ordered_sign':association(np.arange(10)),
      'alphabet':alphabet(z['hist'])}
 for key in ('ordinal','length','synthetic'):
  pooled=agg(z,key,'sign');panel=agg(z,key,'panel')
  a1=association(pooled)
  a1.update(values=pooled,equal_weight=r(means(z['sign'],z[key]),DIS),
            across_single_labels=r(z[key],z['day']),panel=panel,
            fold_centered_r=r(residual(sh,panel),residual(sh,ph)),
            panel_day=ph,panel_order_within_fold=r(residual(sh,panel),residual(sh,np.arange(12))),
            regress={n:predict(z,key,n)for n in ('sheet','season')})
  out[key]=a1
 return out
def run(d):
 out={'historical':dict(day=association(d['historical_day'][2:]),night=association(d['historical_night'][2:]))}
 for name,flag in [('primary',False),('sensitivity',True)]:
  out[name]=section(rows(d,flag))
 return out
if __name__=='__main__':
 d=json.loads(Path('quantities.json').read_text());allout=run(d)
 print('control',allout['historical']['day']['season'])
 for name in ['primary','sensitivity']:
  b=allout[name];print(name,b['n'],b['alphabet'])
  for k in ['ordinal','length','synthetic']:
   o=b[k];print(k,clean(o['season']),clean([o['equal_weight'],o['across_single_labels'],o['fold_centered_r']]))
   for split,g in o['regress'].items():print(split,clean(g['test']),clean(g['reference']))
 write('audit.json',allout)

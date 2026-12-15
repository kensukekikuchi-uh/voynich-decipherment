"""Cross-register ink using non-target imagery only. Source fields and thresholds after
round5-pivot-attachment/bleed_match.py, here with a fixed, nonoverlapping sampling grid.
"""
from locate import img,D,json,sys,sha
from triples import PRE
from functools import lru_cache
from itertools import combinations,islice
from scipy.ndimage import gaussian_filter
from scipy.signal import correlate
import numpy as np
from math import ceil
XY=json.loads((D/'boxes.json').read_text())
r,s,guard=48,19,35
other={'10':'9','57':'58','80':'79','108':'111'}
@lru_cache(None)
def source(k):
 im=img(k).convert('RGB');im.thumbnail((1100,750))
 x={}
 for key,b in XY.items():
  if b['image']==k:x[key[0]]=np.array(b['box'])*np.tile(np.asarray(im.size)/b['original_size'],2)
 return np.asarray(im,dtype=float),x
@lru_cache(None)
def field(k,mode):
 a,box=source(k)
 u,g,b=np.moveaxis(a,-1,0)
 if mode=='pigment':z=(.55*g+.45*b)-u;lo,hi=1.3,10
 else:z=255-(.3*u+.5*g+.2*b);lo,hi=.85,8
 return gaussian_filter(z,lo)-gaussian_filter(z,hi),box
def safe(x,y,boxes):
 # true iff whole closed 39x39 footprint lies outside every enlarged word box.
 out=True
 for x1,y1,x2,y2 in boxes.values():
  out=out & ((x+s<x1-guard)|(x-s>x2+guard)|(y+s<y1-guard)|(y-s>y2+guard))
 return out
def windows(a,n):
 b=np.pad(a,((1,0),(1,0))).cumsum(0).cumsum(1)
 return b[n:,n:]+b[:-n,:-n]-b[:-n,n:]-b[n:,:-n]
def pat(a,b,x,y,px,py,rev,excluded):
 u=a[y-s:y+s+1,x-s:x+s+1]
 if rev:u=u[:,::-1]
 t=u-u.mean()
 if np.linalg.norm(t)<1e-8:return None
 z=b[py-r-s:py+r+s+1,px-r-s:px+r+s+1]
 assert z.shape==(2*(s+r)+1,)*2
 n=2*s+1
 den=np.sqrt(np.maximum(windows(z*z,n)-windows(z,n)**2/t.size,.01))*np.linalg.norm(t)
 q=correlate(z,t,mode='valid',method='fft')/den
 v,h=np.indices(q.shape);ok=safe(px-r+h,py-r+v,excluded)
 q[~np.broadcast_to(ok,q.shape)]=-np.inf
 j,i=np.unravel_index(q.argmax(),q.shape)
 m=((h-i)**2+(v-j)**2>49)&ok
 if not np.isfinite(q[j,i]) or not np.any(m):return None
 assert safe(px-r+i,py-r+j,excluded)
 return [int(px-r+i),int(py-r+j),round(float(q[j,i]),6),round(float(q[j,i]-np.max(q[m])),6)]
def fit(a,b):return np.linalg.lstsq(a,b,rcond=None)[0]
def vec(t):return np.round(t,5).tolist()
def robust(rows,W,H,rev):
 n=len(rows)
 if n<3:return dict(inliers=0,pass_fit=False)
 u=np.array([[1,x,y]for x,y,*_ in rows],dtype=float)
 v=np.array([z[2:4]for z in rows],dtype=float)
 it=combinations(range(n),3);best=None;inx=None
 while True:
  j=list(islice(it,1024))
  if not j:break
  j=np.asarray(j);j=j[np.abs(np.linalg.det(u[j]))>90.]
  if not len(j):continue
  A=np.linalg.solve(u[j],v[j]);ds=np.linalg.norm(u@A-v,axis=2)
  num=(ds<4.).sum(axis=1);loss=np.minimum(ds,4).sum(axis=1)
  i=np.lexsort((loss,-num))[0]
  test=(-int(num[i]),float(loss[i]))
  if best is None or test<best:best=test;inx=np.flatnonzero(ds[i]<4.)
 if inx is None:return dict(inliers=0,pass_fit=False)
 U=u[inx];V=v[inx];A=fit(U,V)
 loo=[]
 for j in range(len(U)):
  ix=np.arange(len(U))!=j
  if np.linalg.matrix_rank(U[ix])==3:loo.append(float(np.linalg.norm(U[j]@fit(U[ix],V[ix])-V[j])))
  else:loo.append(1e6)
 # "well-spread": cover at least a quarter of each preview dimension; require correct handedness.
 spread=np.ptp(U[:,1:],axis=0)/[W,H]
 orientation=np.linalg.det(A[1:])*(-1 if rev else 1)>0
 distinct=all(max(abs(V[i]-V[j]))>2*s for i,j in combinations(range(len(V)),2))
 passed=len(inx)>=5 and min(spread)>=.25 and max(loo)<=8. and orientation and distinct
 return dict(pass_fit=bool(passed),nonoverlap=bool(distinct),inliers=len(inx),retained=inx.tolist(),
  spread=vec(spread),orientation=bool(orientation),leave_one_out_px=vec(np.asarray(loo)),A=vec(A.T),
  residual_px=vec(np.linalg.norm(U@A-V,axis=1)),matrix=A)
def placement(A,a,b,e):
 p,q,u,v=a;points=np.array([[1,x,y]for x in (p,u)for y in(q,v)])@A
 left,top=points.min(axis=0);right,bot=points.max(axis=0)
 x,y,X,Y=b;old=points.mean(axis=0);new=(b[:2]+b[2:])/2
 d=float(np.linalg.norm(new-old))
 den=min((right-left)*(bot-top),(X-x)*(Y-y))
 def common(j,k):return max(0,min(right+j,X)-max(left+j,x))*max(0,min(bot+k,Y)-max(top+k,y))/den
 # Extremal translated overlaps bounded by moving independently by +/- LOO max along each axis.
 values=[common(j,k)for j in (-e,e,0,np.clip(x-left,-e,e),np.clip(X-right,-e,e))
                    for k in (-e,e,0,np.clip(y-top,-e,e),np.clip(Y-bot,-e,e))]
 flag='ambiguous'
 if d-e>20 or max(values)<.5:flag='separate'
 if d+e<=20 and min(values)>=.5:flag='same'
 return dict(predicted=vec(old),actual=vec(new),distance_px=round(d,3),overlap=round(common(0,0),4),
             overlap_bounds=vec(np.asarray([min(values),max(values)])),loo_radius=e,decision=flag)
def trial(f,m,c):
 rev=c!='direct';a=f+'r';b=(other[f]if c=='unrelated'else f)+'v'
 R,ar=field(a,m);V,av=field(b,m);H,W=R.shape;h,w=V.shape
 candidates=[];ignored=0;tg=0
 for x in range(72,W-72,46):
  for y in range(72,H-72,46):
   if not safe(x,y,ar):tg+=1;continue
   px=round((W+w)/2-x if rev else x+(w-W)/2);py=y
   if min(px,py,w-1-px,h-1-py)<r+s:ignored+=1;continue
   q=pat(R,V,x,y,px,py,rev,av)
   if q is None:ignored+=1;continue
   candidates.append([x,y]+q)
 good=[z for z in candidates if z[-2]>=.35 and z[-1]>=.055]
 res=robust(good,W,H,rev);A=res.pop('matrix',None)
 loc={}
 if res['pass_fit']and c=='mirror':
  for k in ar:loc[k]=placement(A,ar[k],av[k],max(res['leave_one_out_px']))
 return dict(a=a,b=b,orientation=c,mode=m,source_wh=[W,H],dest_wh=[w,h],excluded_r=tg,other_skips=ignored,assessed=len(candidates),strong=len(good),
             strong_rows=good,fit=res,location=loc)
def check():
 rng=np.random.default_rng(20261215);a=rng.standard_normal((360,360));b=a[:,::-1]
 assert pat(a,b,180,143,180,143,True,{})[:3]==[179,143,1.]
 assert pat(a,b,180,143,180,96,True,{})[:3]==[179,143,1.]
 assert pat(a,b,180,143,180,143,True,{'M':[169,133,189,153]})is None
 assert safe(15,100,{'T':[70,100,90,103]}) and not safe(16,100,{'T':[70,100,90,103]})
 grid=[[x,y,359-x,y,1.,.9]for x in(73,159,246)for y in (75,225,280)]
 g=robust(grid,360,360,True)
 assert g['pass_fit']and g['inliers']==9
 A=g['matrix'];v=np.array([20,40,80,80])
 assert placement(A,v,np.array([279,40,339,80]),4)['decision']=='same'
 assert placement(A,v,np.array([279,61,339,101]),4)['decision']=='ambiguous'
 assert placement(A,v,np.array([279,75,339,115]),4)['decision']=='separate'
def main():
 check();assert sha((D/'before.md').read_bytes())==PRE
 out=[]
 for f in ('57','10','80','108'):
  for m in ('pigment','dark'):
   for c in ('mirror','direct','unrelated'):
    z=trial(f,m,c);out.append(z);F=z['fit']
    print(f,m,c,z['assessed'],z['strong'],F['inliers'],F['pass_fit'],max(F.get('leave_one_out_px',[-1])),z['location'],flush=True)
 new=json.dumps(out,sort_keys=True,indent=1)+'\n';p=D/'registration.json'
 if '--make'in sys.argv:p.write_text(new)
 else:assert p.read_text()==new
if __name__=='__main__':main()

"""Re-register the facing material without using f2r.15. Computation on original Yale images, not reader crops."""
import numpy as np
from scipy.ndimage import gaussian_filter as gauss,uniform_filter,map_coordinates
from scipy.signal import fftconvolve
from scipy.optimize import least_squares
from acquire import path,sha,Image,Path,json
import gc
def cc(a,b):
 a,b=np.ravel(a).astype(float),np.ravel(b).astype(float)
 a-=a.mean();b-=b.mean()
 return float(np.sum(a*b)/np.sqrt(np.sum(a*a)*np.sum(b*b)+1e-8))
def hi(a):
 high=gauss(a,2.1)-gauss(a,10)
 return np.clip(high/np.sqrt(1+uniform_filter(high*high,41)),-2.5,2.5)
def ccmap(a,b):
 t=a-a.mean();sy,sx=a.shape
 den=(uniform_filter(b*b,t.shape)-uniform_filter(b,t.shape)**2)[sy//2:-sy//2+1,sx//2:-sx//2+1]
 return fftconvolve(b,t[::-1,::-1],mode='valid')/np.sqrt(np.maximum(1e-6,den)*t.size*(t*t).sum())
def geom(x,y):return np.stack((x*0+1,(x-1400)/1000,(y-1800)/1000),axis=-1)
def project(x,y,p):
 d=geom(x,y)@p
 return x+d[...,0],y+d[...,1]
def warp(a,x,y,p,order=1):
 U,V=project(x,y,p)
 return map_coordinates(a,[V,U],order=order)
def mainfit(f,b,green,m=150,h=68):
 t=[];s=[];dx=(b.shape[1]-f.shape[1])//2;dy=(b.shape[0]-f.shape[0])//2
 for j,y in enumerate(range(346,3460,144)):
  for i,x in enumerate(range(307,2430,144)):
   if x-h<2103+90 and x+h>1836-90 and y-h<2295+90 and y+h>2148-90:continue
   r=h+m;v=f[y-h:y+h,x-h:x+h];z=b[y+dy-r:y+dy+r,x+dx-r:x+dx+r]
   A=ccmap(v,z);iy,ix=np.unravel_index(A.argmax(),A.shape)
   assert A.shape==(2*m+1,2*m+1) and np.isfinite(A).all()
   row=[x,y,dx+ix-m,dy+iy-m,A[iy,ix]]
   if (i+j)%2:s.append(row)
   elif min(iy,ix)>0 and max(iy,ix)<2*m and row[4]>=.12:t.append(row)
 T=np.array(t);S=np.array(s)
 K=geom(*T[:,:2].T)
 def fit(z):
  return least_squares(lambda w:K@w-z,[np.median(z),0,0],loss='soft_l1',f_scale=2).x
 p=np.array([fit(z) for z in T[:,2:4].T]).T
 vals=[]
 for x,y,dx,dy,peak in s:
  yy,xx=np.mgrid[y-h:y+h,x-h:x+h];v=f[y-h:y+h,x-h:x+h]
  pred=warp(b,xx,yy,p)
  err=np.linalg.norm(geom(x,y)@p-[dx,dy])
  color=green[y-h:y+h,x-h:x+h].mean()
  vals.append([x,y,dx,dy,peak,cc(v,pred),err,color])
 S=np.array(vals);L=S[np.hypot(S[:,0]-1969,S[:,1]-2221)<=700];G=L[L[:,5]>=.15]
 record=dict(parameters=p.round(6).tolist(),training=len(t),test=len(s),testMedianNCC=np.median(S[:,5]),nTestsAt15=int(np.sum(S[:,5]>=.15)),
             testPeakDistMed=np.median(S[:,6]),local=len(L),localOK=len(G),localOKmedError=np.median(G[:,6]) if len(G)>0 else None,localOKgreen25=int(np.sum(G[:,7]>=.25)),detailsLocal=L.round(4).tolist())
 record['gate']=bool(len(G)>=4 and np.median(G[:,6])<=5 and record['localOKgreen25']>0)
 return record,p
def cmp(F,B,I,p):
 Y,X=np.mgrid[2148:2295,1836:2103]
 t=F[Y,X];z=warp(B,X,Y,p)
 strip=(X>=1850)&(X<=2080)&(abs(Y-(2233-.28*(X-1870)))<=19)
 crops={'roi':strip|True,'strip':strip,'a':strip&(X<1945),'b':strip&(X>=1945)&(X<2000),'c':strip&(X>=2000)}
 dark=(gauss(I,9)-gauss(I,1))
 darkP=warp(dark,X,Y,p);R=warp(I,X,Y,p)
 out={}
 for k,region in crops.items():
  item={'pixels':int(region.sum()),'ncc':cc(t[region],z[region]),'Rmin':float(R[region].min())}
  for thr in [15,25,35]:
   mask=region&(darkP>thr)&(R<170)
   y,x=Y[mask],X[mask]
   item[str(thr)]={'n':len(x)}
   if len(x)<30:continue
   a=np.array([np.mean(F[y+j,x+i]) for j in range(-65,66,5) for i in range(-90,91,5)])
   q=float(a[len(a)//2]);item[str(thr)].update(avg=q,nLow=int((a<=q).sum()),N=len(a),qLow=float(np.mean(a<=q)))
  out[k]=item
 points=np.array([[1850,2239],[1945,2212],[2000,2197],[2080,2174],[1836,2148],[2102,2294]])
 U,V=project(*points.T,p)
 out['nativeBack']=np.column_stack((points,I.shape[1]-1-U,V)).round(2).tolist()
 return out
def main():
 imgs=[np.asarray(Image.open(path('f2'+face))) for face in 'rv']
 green=(imgs[0][:,:,1].astype(int)-imgs[0][:,:,0]>=5)&(imgs[0][:,:,1].astype(int)-imgs[0][:,:,2]>=5)
 res={}
 for i,tag in enumerate(['red','green','blue']):
  F=hi(imgs[0][:,:,i].astype(np.float32));B=hi(imgs[1][:,::-1,i].astype(np.float32))
  rec,p=mainfit(F,B,green)
  rec['crossing']=cmp(F,B,imgs[1][:,::-1,0].astype(np.float32),p)
  print(tag,rec['gate'],rec['testMedianNCC'],rec['localOK'],rec['localOKmedError'],rec['localOKgreen25'],rec['crossing']['strip'],rec['crossing']['nativeBack'][:4],flush=True)
  res[tag]=rec
  if i==0:
   rec0,_=mainfit(F,B[:,::-1],green)
   print("unflipped",rec0['gate'],rec0['testMedianNCC'],rec0['localOK'])
   res['wrongOrientation']=rec0
  del F,B;gc.collect()
 s=json.dumps(res,indent=1,sort_keys=True,allow_nan=False)+'\n';f=Path('registration.json')
 if f.exists():assert f.read_text()==s
 else:f.write_text(s)
if __name__=='__main__':main()

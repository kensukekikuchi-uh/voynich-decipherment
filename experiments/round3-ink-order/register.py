#!/usr/bin/env python3
"""f93r: register Yale visible photograph to a Lazarus processed composite.
Procedures calculate local numerical measurements only; no images are exported.
Lazarus/RIT credit and disclaimers in README.md. Coordinates in Yale native pixels."""
from field import *
from scipy import signal
PATH=CACHE/'093r-laz.jpg'
LAZ='https://drive.usercontent.google.com/download?id=1yMfk6PBNSQnWvbcigLpMnfUAhKFb9uBl&export=download'
SHA='025f78184b7ca45aad0de286134daecee901bb103b5c4f27e69aa698b9f22057'
def load93():
    photographs(['f93r'])
    p=fetch(PATH,LAZ,SHA,11000000)
    with Image.open(p) as f:
        assert f.size==(8176,6132) and f.getexif().get(274)==6
        f.draft('RGB',(4088,3066))
        b=np.ascontiguousarray(np.rot90(np.asarray(f),-1))
    assert b.shape==(4088,3066,3)
    return native('f93r'),b
def highpass(a,sigma=4):
    return np.clip(nd.gaussian_filter(a,sigma)-a-2,0,85)
def block(a,n):
    h,w=a.shape[:2]
    return a[:h//n*n,:w//n*n].reshape(h//n,n,w//n,n,-1).mean((1,3,4),dtype='f')
def sat(a):return np.pad(a.astype('d').cumsum(0).cumsum(1),((1,0),(1,0)))
def box(a,h,w):return a[h:,w:]-a[:-h,w:]-a[h:,:-w]+a[:-h,:-w]
def prep(a):return a,sat(a),sat(a*a)
def ncc(P,T):
    A,s,q=P;h,w=T.shape
    t=T-T.mean()
    local=box(q,h,w)-box(s,h,w)**2/t.size
    den=np.sqrt((t*t).sum()*np.maximum(local,1e-8))
    z=signal.fftconvolve(A,t[::-1,::-1],mode='valid')/den
    z[local<4*t.size]=-1.
    return z
def peak(z):
    y,x=map(int,np.unravel_index(z.argmax(),z.shape))
    return r(z[y,x]),x,y
def coarse(a,b):
    ya=highpass(block(a,8),1.35)
    bb=highpass(block(b,8),1.35)
    P=prep(bb)
    # Two far-apart rectangular areas of the main text body.
    out=[]
    for x0,y0,x1,y1 in [(44,39,151,152),(44,203,151,332),(148,56,267,170)]:
        z=ya[y0:y1,x0:x1];trials=[]
        for i in range(89,126):
            s=i/100
            u=nd.zoom(z,s,order=1,mode='nearest',grid_mode=True)
            c,x,y=peak(ncc(P,u))
            trials.append((c,s,8*(x+u.shape[1]/2),8*(y+u.shape[0]/2)))
        val,scale,x,y=max(trials)
        out.append(dict(corr=val,scale=scale,X=4*(x0+x1),Y=4*(y0+y1),x=x,y=y))
    return out
def initial(q):
    a,b=q[:2]
    dx,dy=b['X']-a['X'],b['Y']-a['Y']
    assert dx==0
    c=(b['y']-a['y'])/dy;s=(a['x']-b['x'])/dy
    tx=a['x']-c*a['X']+s*a['Y'];ty=a['y']-s*a['X']-c*a['Y']
    return np.array([[c,-s,tx],[s,c,ty]],dtype='d')
def at(A,M,box):
    x,y,u,v=box
    Y,X=np.mgrid[y:v,x:u]
    xx=M[0,0]*X+M[0,1]*Y+M[0,2];yy=M[1,0]*X+M[1,1]*Y+M[1,2]
    def get(a):return nd.map_coordinates(a,(yy,xx),order=1,mode='constant',cval=0)
    if A.ndim==2:return get(A)
    return np.stack([get(s) for s in A.transpose(2,0,1)],axis=-1)
def measurements(A,B,M,points,padding=45,d=67):
    for i,(x,y) in enumerate(points):
        a=A[y-d:y+d,x-d:x+d];p=d+padding
        if a.std()<4:continue
        b=at(B,M,[x-p,y-p,x+p,y+p])
        c,X,Y=peak(ncc(prep(b),a))
        if c<.45:continue
        xx,yy=M@[x+X-padding,y+Y-padding,1.]
        yield (x,y,xx,yy,c)
def affine(matches):
    S=matches[:,:2];T=matches[:,2:4];D=np.c_[S,np.ones(len(S))]
    ok=np.ones(len(S),dtype=bool)
    for i in range(6):
        M=np.linalg.lstsq(D[ok],T[ok],rcond=None)[0].T
        err=np.linalg.norm(D@M.T-T,axis=1)
        ok=err<max(1.5,np.median(err)*2.5)
    return M
def errs(M,ms):
    X=np.c_[ms[:,:2],np.ones(len(ms))]
    return np.linalg.norm(X@M.T-ms[:,2:4],axis=1)/np.sqrt(abs(np.linalg.det(M[:,:2])))
def reg(a,b):
    q=coarse(a,b);print('coarse',q,flush=True)
    A=highpass(a.mean(2,dtype='f'));B=highpass(b.mean(2,dtype='f'))
    pts=[(x,y) for y in range(275,3450,177) for x in range(299,2290,173)]
    iM=initial(q)
    print('initial',iM,flush=True)
    first=np.asarray(list(measurements(A,B,iM,pts)))
    print('n matches',len(first), first[:2],flush=True)
    train=first[::2];test=first[1::2]
    M=affine(train);E=errs(M,test)
    print('matrix',M,'median err,NCC',np.median(E),np.median(test[:,4]),'Q90',np.quantile(E,.9),flush=True)
    return q,A,B,train,test,M
if __name__=='__main__':
    a,b=load93()
    reg(a,b)


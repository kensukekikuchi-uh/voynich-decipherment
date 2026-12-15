"""Optical contours from locked image locations, not sediment or ink chronology.
Python 3.12, Pillow, NumPy, SciPy. Sources pinned by sources.py."""
from sources import BASE,path
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates
from scipy.optimize import least_squares
from scipy.signal import find_peaks
from PIL import Image
import math,json
import numpy as np
CONFIG=json.loads((BASE/'annotations.json').read_text())
ANGLES=np.arange(24)*15
def im(name):
    return np.asarray(Image.open(path(name)).convert('RGB'),dtype='float32')
def polar(a,c,r,ang):
    h,w=a.shape[:2]
    rad=np.asarray(r,dtype='float32')[:,None]
    t=np.deg2rad(np.asarray(ang,dtype='float32'))[None,:]
    X=c[0]+rad*np.sin(t);Y=c[1]-rad*np.cos(t)
    good=(X>=2)&(X<w-2)&(Y>=2)&(Y<h-2)
    b=np.stack([map_coordinates(a[:,:,j],[Y,X],order=1,mode='nearest',prefilter=False) for j in range(3)],axis=2)
    return b,good
def score(a,kind):
    red=a[:,:,0]-a[:,:,1]-(a[:,:,1]-a[:,:,2])*.6
    yellow=a[:,:,0]-a[:,:,2]-.25*(a[:,:,0]-a[:,:,1])
    grey=a@np.array([.299,.587,.114])
    if kind=='dark':x=-grey
    elif kind=='red':x=red
    else:x=yellow
    # For broad paint strokes, locate paint-centroid peak instead of its
    # inner or outer edge; preserve this separate in the output.
    if kind=='yellow':return gaussian_filter(x,(4,1))-gaussian_filter(x,(14,1)),x
    return gaussian_filter(x,(.8,1))-gaussian_filter(x,(4.0,1)),x
def sniff(a,c,theta,center,hw,kind):
    r=np.arange(center-hw-5,center+hw+6)
    angle=theta+np.linspace(-1.6,1.6,31)
    sig,valid=polar(a,c,r,angle)
    if (valid.sum(1)<28).any():return None
    b,_=score(sig,kind)
    med=np.median(b,axis=1)
    k=5+np.argmax(med[5:-5])
    bg=np.median(med)
    strength=med[k]-bg
    columns=np.max(b[k-1:k+2],axis=0)
    agree=float(np.mean(columns>max(2.,strength*.55)))
    # Curves must have contrast and tangential continuity, not one dot.
    floor={'red':3.0,'dark':2.05,'yellow':2.4}[kind]
    accepted=bool(strength>=floor and agree>=.62 and abs(r[k]-center)<hw)
    x=float(c[0]+r[k]*np.sin(np.deg2rad(theta)));y=float(c[1]-r[k]*np.cos(np.deg2rad(theta)))
    return dict(theta=float(theta),guess=center,r=int(r[k]),x=round(x,4),y=round(y,4),
       contrast=round(float(strength),5),continuity=round(agree,5),accepted=accepted)
def circle_model(p):
    m=p.mean(0);rad=np.linalg.norm(p-m,axis=1).mean()
    def error(c,P):
        return np.linalg.norm(P-c[:2],axis=1)-c[2]
    q=least_squares(lambda x:error(x,p),[*m,rad]).x
    return q,error
def ellipse_model(p):
    m=p.mean(0);rad=np.linalg.norm(p-m,axis=1).mean()
    def error(c,P):
        a,b,t=c[2:]
        O=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
        return (np.sqrt(np.sum(((P-c[:2])@O/np.array([a,b]))**2,axis=1))-1)*np.mean([a,b])
    q=least_squares(lambda x:error(x,p),[*m,rad,rad,0.1],bounds=([-np.inf,-np.inf,.65*rad,.65*rad,-4*np.pi],[np.inf,np.inf,1.45*rad,1.45*rad,4*np.pi]),max_nfev=1000).x
    return q,error
def stat(ob):
    accepted=[p for p in ob if p and p['accepted']]
    if len(accepted)<6:return dict(n=len(accepted),status='too sparse for a fit')
    a=np.array([(p['x'],p['y']) for p in accepted])
    th=np.array([p['theta'] for p in accepted])
    fitted=[]
    for kind,m in [('circle',circle_model),('ellipse',ellipse_model)]:
        q,f=m(a);r=abs(f(q,a));rel=np.array([np.sqrt(np.mean(r*r)),np.median(r),np.max(r)])
        held=[]
        for j in range(4):
            mask=np.floor(th/90)!=j
            if mask.sum()<6 or not (~mask).sum():continue
            w,fn=m(a[mask,:]);z=fn(w,a[~mask,:])
            held.extend(z.tolist())
        fitted.append(dict(model=kind,params=list(map(float,q)),rms_med_max_px=rel.tolist(),
                           normalized_rms=float(rel[0]/np.mean(q[2:4])),
                           hold_quarter_rms_px=float(np.sqrt(np.mean(np.square(held)))) if held else None))
    return dict(n=len(accepted),fit=fitted)
def jointly(obs):
    names=[k for k,d in obs.items() if len([1 for p in d if p and p['accepted']])>=6]
    if len(names)<2:return None
    P=[np.array([(m['x'],m['y']) for m in obs[k] if m and m['accepted']]) for k in names]
    coords=np.mean(np.vstack(P),axis=0)
    def e(t):
        return np.concatenate([np.linalg.norm(a-t[:2],axis=1)-t[i+2] for i,a in enumerate(P)])
    rhs=least_squares(e,[*coords,*[np.linalg.norm(a-coords,axis=1).mean() for a in P]]).x
    return dict(center_px=rhs[:2].tolist(),lanes=names,radii_px=rhs[2:].tolist(),rms_px=float(np.sqrt(np.mean(e(rhs)**2))))
def angular_wheel(angles):
    a=np.asarray(angles);g=np.diff(np.r_[a,a[0]+360])
    N=len(a);ideal=360/N
    decimals=lambda v:round(float(v),5)
    anchors=a[0]+np.arange(N)*ideal
    e=a-anchors
    # Rotation of a rigid template only translates the error curve. Report
    # angular widths regardless of which cell one begins from.
    return dict(n=len(g),min_max_gap=[decimals(g.min()),decimals(g.max())],
        average_delta=ideal,cv=decimals(g.std()/g.mean()),
        free_phase_equally_spaced_rms_deg=decimals(np.sqrt(np.mean((e-e.mean())**2))),
        gaps=np.round(g,4).tolist())
def run():
    out={}
    for fol,d in CONFIG['figures'].items():
        a=im(d['file']);seed=d['seed'];q={}
        for key,l in d['lanes'].items():
            q[key]=[sniff(a,seed,i,g,l['halfwidth'],l['kind']) for i,g in zip(ANGLES,l['guess'])]
        rows={k:stat(t) for k,t in q.items()}
        joint=jointly(q)
        for ln,b in rows.items():
            print(fol,ln,b['n'],[(z['model'],[round(v,2) for v in z['params']],round(z['normalized_rms'],4),
                   round(z['hold_quarter_rms_px'],2) if z['hold_quarter_rms_px'] is not None else None)
                  for z in b.get('fit',[])])
        print('common center',joint)
        out[fol]=dict(points=q,models=rows,common_circle_center=joint)
    well=angular_wheel(CONFIG['rounding_support']['wellcome_expected_boundary_angles_deg'])
    print('Wellcome photo-marked cells',well)
    (BASE/'geometry.json').write_text(json.dumps(dict(figures=out,wellcome_boundaries=well,
        warning='Arc ridges chosen near rounded priors and should be rechecked in JPEG. Sparse/weak contour is not absence of draft.'),indent=2,sort_keys=True)+'\n')
if __name__=='__main__':run()

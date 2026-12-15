#!/usr/bin/env python3
"""Two f93r crossings and controls. Only descriptive, no calibrated reflectance.
All images at source under terms of custodian; separate visible/multispectral scans.
The Lazarus Project and The Chester F. Carlson Center for Imaging Science at
Rochester Institute of Technology. See README.md."""
from register import *
# Marked by inspection of the visible photograph. Upper and lower word zones aim at
# the inner part of the brown patch, not the full word. No train/test claim for colors.
ZONES=dict(upper=[879,517,924,632],upper_clear=[743,517,790,632],
           lower=[946,2142,1027,2181],lower_clear=[750,2142,815,2181],
           tail=[965,3130,1036,3185],tail_clear=[1110,3130,1181,3185],
           flower_left=[1350,820,1460,920],flower_right=[1780,770,1900,860],
           leaf=[1180,2220,1230,2290],pale=[390,1030,645,1200])
def ink93(a):
    with zipfile.ZipFile(MAP) as z:
        w=np.load(io.BytesIO(z.read('glyph-map/masks/f93r.npz')),allow_pickle=False)
        ink=np.zeros(a.shape[:2],bool)
        good=(w['letter']>=0)&(w['image']==0)
        ink[w['y'][good],w['x'][good]]=True
        return ink
def nearby(A,B,M,D):
    x,y,u,v=D;cx,cy=(x+u)//2,(y+v)//2
    pts=[(X,Y) for X in (x-76,cx,u+76) for Y in (y-76,cy,v+76) if (X,Y)!=(cx,cy)]
    accepted=list(measurements(A,B,M,pts,padding=12,d=60))
    if len(accepted)<2:return M,len(accepted),[0.,0.]
    s=np.array(accepted)
    deltas=s[:,2:4]-np.c_[s[:,:2],np.ones(len(s))]@M.T
    correction=np.median(deltas,axis=0)
    local=M.copy();local[:,2]+=correction
    return local,len(accepted),[r(t) for t in correction]
def corr(c,d):
    c=c.astype(float).ravel();d=d.astype(float).ravel()
    if c.std()<1e-3 or d.std()<1e-3:return None
    return r(np.corrcoef(c,d)[0,1])
def med(c):
    return [r(v) for v in np.median(c,axis=0)] if c.size else None
def bands(X,Y,bg,th):
    def comp(X):
        inside=med(X[th]);outside=med(X[bg])
        return dict(paper_or_paint=outside,ink=inside,green_channel_difference=r(outside[1]-inside[1]) if inside and outside else None)
    return dict(core_px=int(th.sum()),background_px=int(bg.sum()),yale=comp(X),lazarus=comp(Y))
def example(M,A,B,a,b,bg,core,k,D):
    x,y,u,v=D;foot=np.s_[y:v,x:u]
    L,n,d=nearby(A,B,M,D);X=a[foot];Y=at(b,L,D)
    report=bands(X,Y,bg[foot],core[foot])
    report.update(box=D,local_other_patches=n,local_offset=d)
    if k in ('upper','lower','upper_clear','lower_clear'):
        T=A[foot];K=at(B,L,D)
        report.update(registered_dark_stroke_corr=corr(T,K),misplaced_80px=[corr(T,at(B,L,[x+i,y,u+i,v])) for i in [-80,80]])
    return report
def optical_counterexample():
    # Synthetic, not a measurement. Round-trip transmission through non-scattering
    # ink + paint commutes. An opaque pigment would not, for the same geometry.
    u=np.linspace(0.,1.,22);P=.70+.17*u
    stain=.70+.18*u;ink=.34+.05*u
    a=P*stain**2*ink**2;b=P*ink**2*stain**2
    c=P*stain**2;d=c*ink**2
    return dict(bands=len(u),max_abs_difference=r(np.max(abs(a-b))),
                equal_after_8bit=bool(np.all(np.rint(a*255)==np.rint(b*255))),
                opaque_layer_control_mean_difference=r(np.mean(c-d)))
def analyze():
    a,b=load93();q,A,B,train,test,M=reg(a,b)
    ink=ink93(a);bg=~nd.maximum_filter(ink,size=15);core=nd.minimum_filter(ink,size=3)
    e=errs(M,test)
    result=dict(source=LAZ,sha256=SHA,original_hw=[8176,6132],processed_hw=list(b.shape[:2]),
        coarse=q,transform=np.round(M,10).tolist(),accepted=len(test)+len(train),candidate_patches=len(range(275,3450,177))*len(range(299,2290,173)),
        affine_fit_n=len(train),check_n=len(test),check_median_error_px=r(np.median(e)),check_p90_error_px=r(np.quantile(e,.9)),
        check_median_corr=r(np.median(test[:,4])),check_above_12px=int((e>12).sum()),
        zones={k:example(M,A,B,a,b,bg,core,k,D) for k,D in ZONES.items()},counterexample=optical_counterexample())
    for k,Q in result['zones'].items():print(k,Q)
    (ROOT/'stain.json').write_text(json.dumps(result,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':analyze()


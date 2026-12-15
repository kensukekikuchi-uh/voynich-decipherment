#!/usr/bin/env python3
"""Post-failure falsification check on a geometric drawing model. No text read.
Apply the fixed bar metric unchanged to known straight and bowed crossbars,
holding nuisance features equal between members of each pair."""
from davis import *
from scipy.stats import rankdata
def field(shaft,tilt,nib,extension,bow,loop):
    y,x=np.mgrid[0:62,0:70].astype(float)
    # Left stem at x=12; right stem plus loop. Both stems share tilt.
    x=x-tilt*(y-20);x=x-12
    def rect(a,b,c,d):
        return np.hypot(x-np.clip(x,a,b),y-np.clip(y,c,d))
    stems=np.minimum(rect(0,0,20-extension,57),rect(shaft,shaft,11,57))
    ellipse=np.abs(np.hypot((x-shaft-loop)/loop,(y-11)/9)-1)*min(loop,9)
    u=np.clip(x/shaft,0,1)
    line=np.hypot(x-u*shaft,y-(20+4*bow*shaft*u*(1-u)))
    dist=np.minimum(np.minimum(stems,ellipse),line)
    f=ndimage.gaussian_filter((dist<nib/2).astype(float),.8)
    rows,cols=np.where(f>.32);return f[rows.min():rows.max()+1,cols.min():cols.max()+1]
def main():
    stats=[]
    for s,z,n,t,c in itertools.product([12,16,20],[-.14,0.,.14],[3.,5.,7.],[0,6,12],[6,10]):
        a,b=[bow(field(s,z,n,t,d,c)) for d in (0.,.18)]
        stats.append((s,z,n,t,c,a,b))
    v=np.array(stats);out={}
    for label,part in [('all',v)]+[('nib_'+str(n),v[v[:,2]==n]) for n in (3,5,7)]:
        q=part[np.isfinite(part[:,5:]).all(axis=1)]
        a,b=q[:,5],q[:,6];n=len(a)
        ranks=rankdata(np.r_[a,b]);auc=(ranks[n:].sum()-n*(n+1)/2)/(n*n)
        out[label]=dict(pairs=len(part),both_measurable=n,correct_direction=int((b>a).sum()),
            straight_median=rnd(np.median(a)),bowed_median=rnd(np.median(b)),auc=rnd(auc),
            largest_flat=rnd(a.max()),smallest_bowed=rnd(b.min()))
    print(out)
    (ROOT/'synthetic.json').write_text(json.dumps(out,indent=1,allow_nan=False)+'\n')
if __name__=='__main__':main()


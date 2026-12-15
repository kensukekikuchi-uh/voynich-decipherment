"""Check angular layout without reading letters or assigning calendar units."""
from geometry import BASE,CONFIG,im,polar,angular_wheel
from scipy.ndimage import gaussian_filter,gaussian_filter1d
from scipy.signal import find_peaks
import numpy as np, math,json
from itertools import product
D=json.loads((BASE/'divisions.json').read_text())
def trace(name,file,seed,target,d):
    a=im(file);x=[]
    N=0
    for theta in target:
        r=np.arange(d[0],d[1],d[2])
        amin=theta-8
        tr=np.linspace(amin,theta+8,161)
        pic,ok=polar(a,seed,r,tr)
        grey=pic@np.array([.299,.587,.114])
        if name=='Wellcome':
            sig=pic[:,:,0]-pic[:,:,1]-(pic[:,:,1]-pic[:,:,2])*.6
        else:sig=-grey
        # A ray line is contrasted against its angular neighbors. In a small
        # angular range, a true straight radial guide appears near-vertical.
        b=gaussian_filter(sig,(1.4,.85))-gaussian_filter(sig,(1.4,5.5))
        trial=[]
        ii=np.arange(len(r))
        for mid,slope in product(np.arange(theta-4,theta+4.01,.15),np.linspace(-3,3,13)):
            ang=mid+(r-np.mean(r))*slope/np.ptp(r)
            cc=np.rint((ang-amin)*10).astype(int)
            v=b[ii,cc]
            mask=ok[ii,cc]
            if mask.mean()<.95:continue
            vv=v[mask]
            q1=np.median(vv[:len(vv)//2]);q2=np.median(vv[len(vv)//2:])
            scor=(q1+q2)/2-max(0.,abs(q1-q2)-2)*.1
            trial.append((scor,mid,slope,q1,q2))
        f,ang,slope,t,bm=max(trial)
        accepted=min(t,bm)>({'Wellcome':3.0,'67r2':1.1}[name]) and abs(ang-theta)<=3.95
        x.append(dict(approx=theta,angle=round(float(ang%360),5),drift_across_band=round(float(slope),5),
                      contrast=float(f),inner=float(t),outer=float(bm),accepted=bool(accepted)))
        N+=int(accepted)
    # At least eight legible consecutive boundaries needed to compare observed
    # adjacent angular gaps; when some are weak, do not close gaps across two.
    valid=[]
    for i,g in enumerate(x):
        h=x[(i+1)%len(x)]
        if g['accepted'] and h['accepted']: valid.append((h['angle']-g['angle'])%360)
    return dict(all_found=N==len(target),n_accepted=N,n_requested=len(target),fitted=x,
         eligible_adjacent_gaps_deg=valid,mean_gap_deg=float(np.mean(valid)) if valid else None,
         sd_gap_deg=float(np.std(valid)) if valid else None,
         bounds=[float(np.min(valid)),float(np.max(valid))] if valid else None,
         geometric_sensitivity_using_all_rounded_priors=angular_wheel(sorted(t%360 for t in target)),
         cannot_compare_if_fewer_than_8_adjacent=len(valid)<8)
def run():
    out={'f67r2':trace('67r2','67r.jpg',[3690,1470],D['f67r2_guesses'],[515,950,4]),
         'Wellcome':trace('Wellcome','ms438-p52.jpg',[609,783],D['wellcome_guesses'],[198,238,1])}
    for k,v in out.items():
        print(k,v['n_accepted'],len(v['eligible_adjacent_gaps_deg']),v['bounds'],[(p['approx'],p['angle'],p['accepted'],round(p['contrast'],1)) for p in v['fitted']])
    (BASE/'division-results.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':run()

"""Photometric check of APUG 557 f.354r, fixed before computational registration.
Pillow, NumPy, SciPy. Analyses original scans, not edited images. No manuscript image is exported.
"""
from pathlib import Path
import sys,hashlib,json
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.signal import fftconvolve
import numpy as np
HERE=Path(__file__).resolve().parent
FILES={'557-354r.jpg':'92a18d2c6888056b9280bf693b6eb3376eb564178537cf71241ba8e6f594fb2e',
       '557-354v.jpg':'fbb45ff2fb1eafa6992a90600b7d4917f07c08e968d0a421983f9a970b2504e3',
       'b-arch.jpg':'be6f90f9eea325001d174bc267ec2104e3f5ae80ca406962bcf72b5adbe74e79'}
TRAIN=(335,1155,1085,1246)
TEST=(335,1268,1085,1404)
def ink(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==FILES[path.name]
    with Image.open(path) as im:
        p=np.array(im.convert('L'),dtype=float)
    return gaussian_filter(p,22)-gaussian_filter(p,3)
def window(p,region,dx=0,dy=0,border=0):
    l,t,r,b=region
    return p[t+dy-border:b+dy+border,l+dx-border:r+dx+border]
def std(p):return (p-p.mean())/p.std()
def fit(target,source):
    R=56;P=std(window(target,TRAIN))
    S=window(source,TRAIN,border=R);T=np.ones_like(P)
    G=lambda x,y:fftconvolve(x,y[::-1,::-1],mode='valid')/P.size
    sig=np.sqrt(G(S*S,T)-G(S,T)**2)
    cor=G(S,P)/sig
    j,i=np.unravel_index(cor.argmax(),cor.shape);dx=int(i-R);dy=int(j-R)
    assert np.isclose((P*std(window(source,TRAIN,dx,dy))).mean(),cor[j,i])
    Z=std(window(target,TEST));A=std(window(source,TEST,dx,dy))
    values=np.fft.irfft((np.fft.rfft(A,axis=1)*np.conj(np.fft.rfft(Z,axis=1))).sum(axis=0),n=Z.shape[1])/Z.size
    assert np.isclose(values[0],(A*Z).mean())
    assert np.isclose(values[11],(A*np.roll(Z,11,axis=1)).mean())
    return dict(source_dx=dx,source_dy=dy,fit=round(float(cor[j,i]),6),
        held=round(float(values[0]),6),rank=int((values>=values[0]).sum()),shifts=len(values),
        max_shift=int(values.argmax()),max_cyclic=round(float(values.max()),6),
        cyclic_percentile_95=round(float(np.percentile(values,95)),6))
def main(D):
    plan=hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest()
    assert plan=='5b5e51cca7073450414b8d804b33d945abde30c0152e3a287cd08da78a29a158'
    t,addr,wrong=[ink(D/f)for f in FILES]
    allfit={name:{'mirrored':fit(t,src[:,::-1]),'direct':fit(t,src)}
            for name,src in [('same_leaf_354v',addr),('different_leaf_353r',wrong)]}
    def passes(d):
        m,v=d['mirrored'],d['direct']
        return m['held']>.10 and m['held']-v['held']>=.05 and m['rank']*20<=m['shifts']
    result=dict(plan_sha256=plan,source_hashes=FILES,train=TRAIN,test=TEST,
        fit=allfit,satisfies={k:passes(f)for k,f in allfit.items()})
    (HERE/'wrapper.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(result)
if __name__=='__main__':main(Path(sys.argv[1]))

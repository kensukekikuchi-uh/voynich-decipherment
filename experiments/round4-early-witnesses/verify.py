"""Independent verification: manual windows and cyclic shifts, no FFT or refitting.
Numerical changes in libraries may affect rounding at the last decimal only.
"""
from pathlib import Path
import sys,hashlib,json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, label
H=Path(__file__).resolve().parent
D=Path(sys.argv[1])
L=json.loads((H/'sources.json').read_text())['sources']
if '--all' in sys.argv: names=set(L)
else: names={name for name,z in L.items()if z['required_for_photometry']}
for name in names:
    p=D/name
    assert p.stat().st_size == L[name]['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==L[name]['sha256'],name
    if L[name]['px']:
        with Image.open(p)as image:
            assert tuple(L[name]['px'])==image.size
            image.verify()
print(f'checked {len(names)} source files')
W=json.loads((H/'wrapper.json').read_text())
C=json.loads((H/'controls.json').read_text())
assert hashlib.sha256((H/'PLAN.md').read_bytes()).hexdigest()==W['plan_sha256']
assert hashlib.sha256((H/'CHECKS.md').read_bytes()).hexdigest()==C['plan']
assert W['train']==[335,1155,1085,1246] and W['test']==[335,1268,1085,1404]
assert C['control_f353v_receiver']['train']==[65,320,205,860] and C['control_f353v_receiver']['test']==[65,920,205,1490]
def ink(name):
    with Image.open(D/name)as im:x=np.asarray(im.convert('L'),dtype='float64')
    return gaussian_filter(x,22)-gaussian_filter(x,3)
a,b,c,d=map(ink,['557-354r.jpg','557-354v.jpg','b-arch.jpg','557-353v.jpg'])
def eq(x,y):
    assert abs(x-y)<5.01e-7, (x,y)
def normalize(f):
    u=f-f.mean()
    return u/np.sqrt((u*u).sum())
for dst,src,reg,out in [(a,b,W,W['fit']['same_leaf_354v']),(a,c,W,W['fit']['different_leaf_353r']),(d,c,C['control_f353v_receiver'],C['control_f353v_receiver'])]:
    for hand in ['mirrored','direct']:
        rec=out[hand]
        dx=rec['source_dx'];dy=rec['source_dy']
        m=np.fliplr(src) if hand=='mirrored' else src
        for band,field in (('train','fit'),('test','held')):
            x,y,r,t=reg[band]; z=normalize(dst[y:t,x:r]); q=normalize(m[y+dy:t+dy,x+dx:r+dx])
            eq(float((z*q).sum()),rec[field])
        values=[float((np.roll(z,i,axis=1)*q).sum()) for i in range(r-x)]
        assert sum(b>=values[0]for b in values)==rec['rank']
        eq(np.quantile(values,.95),rec['cyclic_percentile_95'])
        eq(max(values),rec['max_cyclic'])
        assert values.index(max(values))==rec['max_shift']
        if src is b:
            for h in C['f354r_other_bands']:
                off=h['y_offset'];zh=dst[y+off:t+off,x:r]
                eq(zh.std(),h['recto_contrast_sd'])
                eq((q*normalize(zh)).sum(),h[hand])
# Unscored, descriptive check: project center of largest saturated red region
# from the verso into recto coordinates using the upper-address shift alone.
with Image.open(D/'557-354v.jpg')as im:
    rgb=np.asarray(im.convert('RGB'),float);u,g,v=np.moveaxis(rgb,2,0)
idx,n=label((u>70)&(u>1.9*g)&(u>1.4*v))
blob=np.argmax(np.bincount(idx.ravel())[1:])+1
y,x=np.where(idx==blob)
s=W['fit']['same_leaf_354v']['mirrored']
print('verso red region centroid, px',round(x.mean(),1),round(y.mean(),1))
print('predicted on recto, px',round(idx.shape[1]-1-x.mean()-s['source_dx'],1), round(y.mean()-s['source_dy'],1))
print('OK: original input pinning, direct correlations and all cyclic ranks')
S=json.loads((H/'disjoint.json').read_text())
assert S['train']==[335,1155,1085,1201] and S['test']==[335,1313,1085,1404]
assert hashlib.sha256((H/'DISJOINT.md').read_bytes()).hexdigest()==S['plan_sha256']
# For sensitivity verification deliberately do not read any rows in the training
# block after decoding the source. Filtering below begins at the raw split.
def lower(name):
    with Image.open(D/name)as im: x=np.asarray(im.convert('L'),dtype='float64')[1257:]
    return gaussian_filter(x,22)-gaussian_filter(x,3)
r=normalize(lower('557-354r.jpg')[56:147,335:1085])
for group,name in [('same_leaf_354v','557-354v.jpg'),('different_leaf_353r','b-arch.jpg')]:
    src=lower(name)
    for k,z in S['fit'][group].items():
        dx,dy=z['source_dx'],z['source_dy']
        m=np.fliplr(src)if k=='mirrored'else src
        q=normalize(m[56+dy:147+dy,335+dx:1085+dx])
        vals=[(q*np.roll(r,i,axis=1)).sum()for i in range(750)]
        eq(vals[0],z['held'])
        assert sum(x>=vals[0]for x in vals)==z['rank']
print('OK: raw-disjoint test only, independent direct comparison')

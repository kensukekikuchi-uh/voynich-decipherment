"""Literal held-out blank and same-spread ink controls. See CHECKS.md."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
import check_wrapper as cw
def main(D):
    plan=hashlib.sha256((cw.HERE/'CHECKS.md').read_bytes()).hexdigest()
    assert plan=='acea4d00ae803675cffdd98fed9570172d8d522889641a679b812f278787d148'
    W=json.loads((cw.HERE/'wrapper.json').read_text())
    r,v,text=[cw.ink(D/k)for k in cw.FILES]
    same=W['fit']['same_leaf_354v']
    blanks=[]
    for dy in (-1050,0,620):
        target=cw.window(r,cw.TEST,dy=dy)
        d=dict(y_offset=dy,recto_contrast_sd=round(float(target.std()),6))
        for k,src in [('mirrored',v[:,::-1]),('direct',v)]:
            z=same[k]
            a=cw.window(src,cw.TEST,z['source_dx'],z['source_dy'])
            d[k]=round(float(np.corrcoef(a.ravel(),target.ravel())[0,1]),6)
            if not dy:assert d[k]==z['held']
        blanks.append(d)
    cw.FILES['557-353v.jpg']='7b3d95f730d9c164183d6cc84aa23c1e53b1e211e2f12694d9ec44cf4e712ed8'
    other=cw.ink(D/'557-353v.jpg')
    orig=cw.TRAIN,cw.TEST
    cw.TRAIN=(65,320,205,860);cw.TEST=(65,920,205,1490)
    control=dict(train=cw.TRAIN,test=cw.TEST,mirrored=cw.fit(other,text[:,::-1]),direct=cw.fit(other,text))
    cw.TRAIN,cw.TEST=orig
    out=dict(plan=plan,f354r_other_bands=blanks,control_f353v_receiver=control)
    print(out)
    (cw.HERE/'controls.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]))

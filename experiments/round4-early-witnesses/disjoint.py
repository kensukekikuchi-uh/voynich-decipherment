"""Re-fit on raw-disjoint bands; see DISJOINT.md."""
from pathlib import Path
from PIL import Image
import check_wrapper as w
import numpy as np
from scipy.ndimage import gaussian_filter
import hashlib,json,sys
def separated(f):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==w.FILES[f.name]
    with Image.open(f)as img:x=np.asarray(img.convert('L'),float)
    return np.vstack([gaussian_filter(h,22,mode='reflect')-gaussian_filter(h,3,mode='reflect')for h in (x[:1257],x[1257:])])
def main(D):
    plan=hashlib.sha256((w.HERE/'DISJOINT.md').read_bytes()).hexdigest()
    assert plan=='03314bbd763daaaaf80abab871fe3b153f7923f45f4e91ce9dc43e1740be867e'
    w.TRAIN=(335,1155,1085,1201);w.TEST=(335,1313,1085,1404)
    assert w.TRAIN[3]+56==w.TEST[1]-56==1257
    t,reverse,wrong=[separated(D/k)for k in w.FILES]
    allfit={q:{'mirrored':w.fit(t,s[:,::-1]),'direct':w.fit(t,s)}
            for q,s in [('same_leaf_354v',reverse),('different_leaf_353r',wrong)]}
    def passes(d):
        m,v=d['mirrored'],d['direct']
        return m['held']>.10 and m['held']-v['held']>=.05 and m['rank']*20<=m['shifts']
    result=dict(plan_sha256=plan,train=w.TRAIN,test=w.TEST,
        fit=allfit,satisfies={k:passes(r)for k,r in allfit.items()})
    (w.HERE/'disjoint.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(result)
if __name__=='__main__':main(Path(sys.argv[1]))

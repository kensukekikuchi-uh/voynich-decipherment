"""Sensitivity across four readings of the gathering; all chapter shifts and witnesses re-selected under the null."""
import symptoms as sy
import bifolia as bf
from pathlib import Path
import numpy as np,json
def sweep(src,kind):
    V=list(sy.D[src][kind])
    X,n=sy.features(list(sy.D[src][kind].values()))
    i,j=np.triu_indices(len(V),k=1)
    B,terms=sy.read_index(False)
    Y=sy.cos(B)
    allness=[]
    labels=[]
    for r in bf.readings:
        order=[x for x in bf.pages(r) if x!='f76r']
        back=np.array([order.index(v) for v in V])
        for k,chapters in [('A',sy.A),('M',sy.M)]:
            for st,a in enumerate(sy.windows(chapters),1):
                a=np.array(a)[back]-1
                allness.append(Y[a[i],a[j]])
                labels.append((r,k,st))
    XX=sy.unit(np.array(allness))
    out={'n':len(XX),'retained':n}
    for mode,p in null.items():
        R=np.zeros(len(p))
        for off in range(0,len(p),1000):
            q=p[off:off+1000]
            v=sy.unit(X[q[:,i],q[:,j]])@XX.T
            R[off:off+len(q)]=v.max(axis=1)
            if off==0:
                out['argmax']=labels[int(v[0].argmax())]
                out['best_per_reading']={r:round(float(max(s for l,s in zip(labels,v[0]) if l[0]==r)),6) for r in bf.readings}
        out[mode]=sy.stats(R)
    return out
if __name__=='__main__':
    sy.rng=np.random.default_rng(810741)
    null=sy.shuffles(sy.Vlabels)
    data={}
    for src in bf.P:
        data[src]={}
        for kind in ['prefix3','exact']:
            r=sweep(src,kind);data[src][kind]=r
            print(src,kind,r['argmax'],r['free']['observed'],r['free']['p'],r['GZ']['p'])
    Path('rescan.json').write_text(json.dumps(data,indent=2)+'\n')


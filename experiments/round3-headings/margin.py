"""Estimate baseline left-edge coordinates from original Q20 ink with Allen anchors; no word classification."""
from geometry import *
import re
def page_geometry(tag,imgsha,z,heights):
    base=DATA/'raw'/(tag+'.jpg')
    assert digest(base)==imgsha
    raw=np.asarray(Image.open(base).convert('L'))
    with np.load(io.BytesIO(z.read('glyph-map/masks/'+tag+'.npz')),allow_pickle=False)as p:
        m={k:p[k]for k in p.files}
    num={w:i for i,w in enumerate(m['words'])}
    wo=m['word']
    keep=(m['letter']>=0)&(m['images'][m['image']]==tag)
    if np.any(wo[1:]<wo[:-1]):
        sort=np.argsort(wo,kind='stable');m.update({k:m[k][sort]for k in ('x','y','word','letter')});wo=m['word'];keep=keep[sort]
    starts=np.searchsorted(wo,np.arange(len(num)+1))
    def idx(key,j):
        if key not in num:return np.empty(0,dtype=int)
        i=num[key];a=slice(starts[i],starts[i+1]);sel=keep[a].copy()
        if j is not None:sel&=(m['letter'][a]==j if j>=0 else m['letter'][a]>=1)
        return starts[i]+np.flatnonzero(sel)
    out=[]
    for name in num:
        if not name.endswith('.w1'):continue
        where=name[:-3]
        if where not in heights or where.split('.')[0]!=tag:continue
        h=heights[where]
        ix=idx(name,0);iy=idx(name,1);iz=idx(where+'.w2',None)
        if not len(iy):iy=idx(where+'.w2',0)
        baseidx=np.r_[idx(name,-1),iz]
        if min(len(ix),len(iy),len(baseidx))<8:continue
        yc=float(np.median(m['y'][baseidx]));xx=m['x'];yy=m['y']
        outbox=[int(min(xx[ix].min(),xx[iy].min())),int(yc)]
        def position(ids):
            full=int(np.min(xx[ids]))
            cand=ids[np.abs(yy[ids]-yc)<=.55*h]
            if len(cand)<6:return full,None
            x=xx[cand];y=yy[cand]
            win=raw[max(0,int(yc-1.1*h)):int(yc+1.1*h),max(0,int(x.min()-h)):int(x.max()+h)]
            contrast=np.percentile(win,77)-win
            threshold=np.percentile(win,77)-max(16,.44*max(38,float(np.percentile(contrast,98.8))))
            accepted=x[raw[y,x]<=threshold]
            return full,float(np.quantile(accepted,.1))if len(accepted)>=6 else None
        (f1,b1),(f2,b2)=position(ix),position(iy)
        out.append(dict(loc=where,y=yc,h=h,x1=b1,x2=b2,extent1=f1,extent2=f2))
    return out
if __name__=='__main__':
    import gzip
    d=json.loads(gzip.decompress((HERE/'clearance.json.gz').read_bytes()))
    hh={r['loc']:r['h']for r in d['rows']}
    with zipfile.ZipFile(MAP)as z:
        r={k:page_geometry(k,d['pages'][k]['sha256'],z,hh)for k in TAGS}
    print('lines',sum(map(len,r.values())),flush=True)
    (HERE/'margins.json.gz').write_bytes(gzip.compress(json.dumps(r,separators=(',',':'),sort_keys=True).encode(),mtime=0))

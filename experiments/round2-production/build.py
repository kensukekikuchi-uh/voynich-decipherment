#!/usr/bin/env python3
"""Prepare the two numerical packages used in PLAN A and C from checked Yale images."""
from layout import *
import ink,components
from ink import *
from components import pieces,identify
def extract():
    setup()
    Z=parse(transfile('ZL3b-n.txt'))
    z=zipfile.ZipFile(MAP);meta=read_allen(z)
    tagset={'a','y','qo','d','ch','o'}
    vectors=[];labels=[];seen=co.Counter()
    for pg in sorted(p for p in PHOTOS if LOOKUP[p]==20):
        raw=np.asarray(Image.open(DATA/'raw'/(pg+'.jpg')).convert('L'))
        with np.load(io.BytesIO(z.read('glyph-map/masks/'+pg+'.npz')),allow_pickle=False) as m:
            for loc,img,X,Y in groups_mask(m):
                if loc not in Z or img!=pg:continue
                L=Z[loc]
                if len(L.mark)<1:continue
                ans=measure_line(X,Y,raw,keep_fg=True)
                if ans is None:continue
                x0,h,dice,results=ans
                t=pieces(results['raw']['fg'],h)
                if t is None:continue
                V,B=t
                # Raw components proposed and measured before matching an EVA category.
                centers,trust,held=anchors(L,meta,img,seen)
                centers-=x0;blank=np.zeros_like(centers,dtype='i1')
                keep={}
                for j,(x,y,u,v) in enumerate(B):
                    name,slot,_=identify(L,centers,blank,blank,x,u)
                    if name in tagset:
                        key=(name,slot);area=(u-x)*(v-y)
                        if key not in keep or keep[key][0]<area:keep[key]=(area,j)
                # One largest projected observation per location/category in stratum.
                tags={j:k for (k,_),(_,j) in keep.items()}
                for j,vec in enumerate(V):
                    labels.append((pg,int(loc.partition('.')[2]),tags.get(j,'?')))
                    vectors.append(vec)
        print('Shape',pg,len(vectors),flush=True)
    return np.vstack(vectors),np.array(labels,dtype=[('page','U8'),('no','i2'),('tag','U2')])
def main():
    (DATA/'prod').mkdir(parents=True,exist_ok=True)
    photographs(PHOTOS)
    ink.SHEETS=PHOTOS
    # Recompute fresh photographs for all predeclared Q13/Q20 endpoints.
    x,_,_=ink.process(pages=PHOTOS)
    keep=(x['raw_gap']>=0)&(x['zl']==1)
    fields=['page','no','pair','zl','it','rf','raw_gap']
    typ=np.dtype([(j,x.dtype.fields[j][0]) for j in fields])
    y=np.empty(int(keep.sum()),dtype=typ)
    for j in fields:y[j]=x[j][keep]
    assert set(y['page'])==set(PHOTOS)
    np.savez_compressed(ROOT/'interior_raw.npz',raw=y)
    v,r=extract()
    print('Shapes',v.shape,len(r),len(set(r['page'])),flush=True)
    np.savez_compressed(DATA/'prod'/'raw20.npz',v=v,r=r)
if __name__=='__main__':main()


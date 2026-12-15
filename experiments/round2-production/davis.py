#!/usr/bin/env python3
"""Archive compact per-glyph coverage and one geometric contrast for DIAGNOSTIC.md."""
from layout import *
from ink import *
from pairs import cleanwords,rnd
from hand import compare,matrix,discrepancy
import itertools
from functools import lru_cache
EXTRA={'2':['f26r','f31v','f34r'],'3':['f58r','f58v','f65v']}
IDX={'default':0,'light':1,'dark':2}
def indexes():
    targets=set(PHOTOS+sum(EXTRA.values(),[]))
    with zipfile.ZipFile(MAP) as z:
        loc=parse(transfile('ZL3b-n.txt'))
        words={}
        for d in table(z,'words'):
            if d['image'] not in targets or d['locus'] not in loc:continue
            L=loc[d['locus']];idx=int(d['word'])-1
            w=d['reading'].replace(' ','')
            if not re.fullmatch('[a-z]+',w) or idx>=len(L.words) or L.words[idx]!=w:continue
            words[d['word_id']]=(w,int(d['locus'].split('.')[1]))
        entries=co.defaultdict(list)
        for q in table(z,'letters'):
            if q['word_id'] not in words or q['eva'] not in ('k','n'):continue
            w,row=words[q['word_id']];i=int(q['letter'])-1;name=q['eva']
            if w[i]!=name:continue
            if name=='k' and i>0 and w[i-1:i+2]=='ckh':continue
            if name=='n' and not (i==len(w)-1 and w[-2:]=='in'):continue
            box=tuple(int(q[k]) for k in ['x0','y0','x1','y1'])
            entries[q['image']].append((row,name,box))
        return entries
@lru_cache(None)
def weights(n):
    L=np.arange(10)[:,None]*n/10;R=L+n/10
    p=np.arange(n)[None,:]
    return np.maximum(0.,np.minimum(R,p+1)-np.maximum(L,p))*10/n
def bow(D):
    # Vertical bands lie mostly within the lower half of a k box. Estimate
    # centroids of two shafts using bounded dark-ink mass on that interval.
    h,w=D.shape
    if min(h,w)<18:return np.nan
    a=ndimage.gaussian_filter(D,.8)
    profile=a[round(.50*h):round(.82*h)].mean(axis=0)
    x=np.arange(w);left=(x>=0)&(x<=.36*w);right=(x>=.3*w)&(x<.82*w)
    li,ri=np.nonzero(left[:,None]&right[None,:]&((x[None,:]-x[:,None])>=.22*w)&((x[None,:]-x[:,None])<=.63*w))
    if not len(li):return np.nan
    k=np.argmax(profile[li]+profile[ri]);l,r=li[k],ri[k]
    if min(profile[l],profile[r])<.30:return np.nan
    sep=r-l
    if sep<9:return np.nan
    trace=[]
    for u in (.22,.3,.45,.5,.55,.7,.78):
        col=int(round(l+sep*u));v=a[:round(h*.56),max(col-1,0):col+2].mean(axis=1)
        y=np.arange(len(v));z=np.maximum(v-.29,0.)**2
        if not len(z) or z.max()<.025:return np.nan
        centre=int(z.argmax());z*=np.exp(-.5*((y-centre)/max(1,h*.065))**2)
        trace.append(float(y@z/z.sum()))
    return abs(np.mean(trace[2:5])-.25*(trace[0]+trace[1]+trace[5]+trace[6]))/sep
def build():
    setup();photos=PHOTOS+sum(EXTRA.values(),[])
    entries=indexes()
    # Full recomputation expects the recorded snapshots; no synthetic glyphs.
    photographs(photos)
    agg=[];vec=[]
    for pg in sorted(photos):
        img=np.asarray(Image.open(DATA/'raw'/(pg+'.jpg')).convert('L'))
        for row,name,(x,y,u,v) in entries[pg]:
            patch=img[y:v+1,x:u+1].astype(float);h,w=patch.shape
            if h<10 or w<8 or h>200 or w>200:continue
            bg=np.percentile(patch,90);dark=np.percentile(patch,3)
            if bg-dark<20:continue
            D=np.clip((bg-patch)/(bg-dark),0,1)
            attr=bow(D) if name=='k' else np.nan
            ag=[np.r_[(weights(h)@(D>t)@weights(w).T).ravel(),np.log(w/h)] for t in [.44,.30,.58]]
            agg.append((pg,row,name,attr));vec.append(ag)
    info=np.array(agg,dtype=[('pg','U8'),('row','i2'),('cat','U1'),('bow','f4')])
    V=np.asarray(vec,dtype=np.float32)
    print('observations',len(V),'bow',int(np.isfinite(info['bow']).sum()),flush=True)
    np.savez_compressed(DATA/'prod'/'metrics.npz',info=info,v=V)
def aggregate():
    with np.load(DATA/'prod'/'metrics.npz',allow_pickle=False) as z:info=z['info'];V=z['v']
    Z=cleanwords(transfile('ZL3b-n.txt'))
    output={}
    for pg in sorted(set(info['pg'])):
        order=np.array(sorted(Z[pg]));nt=len(order)
        sel=(info['pg']==pg)
        assert np.isin(info['row'][sel],order).all()
        for tag in ('k','n'):
            use=sel&(info['cat']==tag)
            idx=np.searchsorted(order,info['row'][use])+1
            for mode,i in IDX.items():
                ns,k=matrix(V[use,i].astype('d'),idx,nt)
                output[f'{pg}_{tag}_{mode}']=np.vstack((ns,k))
            if tag=='k':
                ok=np.isfinite(info['bow'][use]);b=info['bow'][use][ok]
                output[f'{pg}_bow']=np.vstack((idx[ok],b.astype('d')))
    np.savez_compressed(ROOT/'davis.npz',**output)
def main():
    if '--build' in sys.argv:build();aggregate()
    words=cleanwords(transfile('ZL3b-n.txt'))
    with np.load(ROOT/'davis.npz',allow_pickle=False) as f:cache={k:f[k] for k in f}
    def med(pg):
        v=cache[pg+'_bow'][1]
        return dict(n=len(v),median=rnd(np.median(v)) if len(v) else None)
    def family(pages):
        stats={p:med(p) for p in pages}
        use=[x['median'] for x in stats.values() if x['n']>=4]
        return dict(pages=stats,median_of_pages=rnd(np.median(use)) if use else None,n_gt3=len(use))
    def trial(pg,breakpt):
        t=breakpt;L=words[pg];order=sorted(L)
        i=slice(t-12,t);j=slice(t,t+12)
        res=dict(pg=pg,page=pg,after=t,para=L[order[t]][1])
        for mode in IDX:
            for tag in ('k','n'):
                s=cache[f'{pg}_{tag}_{mode}'];ns,k=s[0],s[1:]
                z=discrepancy(i,j,ns,k)
                if z is not None:res[f'{tag}_{mode}']=rnd(z)
                res[f'{tag}_counts']=[int(ns[i].sum()),int(ns[j].sum())]
            vals=[res.get(f'{q}_{mode}') for q in ('k','n')]
            if None not in vals:res[mode]=rnd(np.mean(vals))
        lines,b=cache[pg+'_bow']
        x=b[(lines>t-12)&(lines<=t)];y=b[(lines>t)&(lines<=t+12)]
        if min(len(x),len(y))>=4:
            res['bow_counts']=[len(x),len(y)];res['bow_medians']=[rnd(np.median(x)),rnd(np.median(y))]
            res['bow']=rnd(np.median(y)-np.median(x))
        return res
    rows={pg:[trial(pg,x) for x in range(12,len(words[pg])-11)] for pg in PHOTOS if LOOKUP[pg]==20}
    target=rows['f115r'][0];others=[x for p,v in rows.items() if p!='f115r' for x in v]
    ctrl=dict(other_pages_line12=[x for x in others if x['after']==12],
              other_paragraphs=[x for x in others if x['para']],within_f115r=rows['f115r'][1:])
    tests={g:{v:compare(target,x,v) for v in list(IDX)+['k_default','n_default','bow']} for g,x in ctrl.items()}
    check=dict(Q13_H2=[pg for pg in PHOTOS if LOOKUP[pg]==13],
               Q20_H3=[pg for pg in PHOTOS if LOOKUP[pg]==20 and pg!='f115r'],EXT_H2=EXTRA['2'],EXT_H3=EXTRA['3'])
    medians={g:family(x) for g,x in check.items()}
    print('diagnostic',target,flush=True)
    for g,x in medians.items():print(g,x['median_of_pages'],x['n_gt3'])
    for g,x in tests.items():
        print(g,{name:(v['rank'],v['control_windows']+1) if v is not None else None for name,v in x.items()})
    (ROOT/'davis.json').write_text(json.dumps(dict(target=target,checks=medians,comparisons=tests,windows=rows),indent=1,allow_nan=False)+'\n')
if __name__=='__main__':main()


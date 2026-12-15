#!/usr/bin/env python3
"""Plan C: equal-window hand-break comparison by pages. No hand label used."""
from layout import *
from pairs import cleanwords,rnd
from prepare import FILES,transfile
from scipy.spatial.distance import cdist
import numpy as np, json
TYPES=['o','y','d','a','qo','ch']
def matrix(v,lines,nt):
    n=len(v)
    inc=np.zeros((n,nt))
    inc[np.arange(n),lines-1]=1.
    ns=inc.sum(axis=0)
    if n:
        # Keep each kernel's sums by line: enough for arbitrary contiguous windows.
        mat=cdist(v,v,metric='sqeuclidean')
        mat*=(-1/16);np.exp(mat,out=mat)
        out=(inc.T@mat)@inc
    else:out=np.zeros((nt,nt))
    return ns,out
def generate():
    with np.load(DATA/'prod'/'raw20.npz',allow_pickle=False) as f:
        v=f['v'];r=f['r']
    assert len(v)==len(r)
    Z=cleanwords(transfile('ZL3b-n.txt'))
    out={}
    for pg in sorted(set(r['page'])):
        ids=np.flatnonzero(r['page']==pg);p=r[ids]
        nt=len(Z[pg]);order=np.array(sorted(Z[pg]));assert set(p['no'])<=set(order)
        ordinals=np.searchsorted(order,p['no'])+1
        for tag in TYPES+['all']:
            u=np.arange(len(p)) if tag=='all' else np.flatnonzero(p['tag']==tag)
            ns,k=matrix(v[ids[u]],ordinals[u],nt)
            out[pg+'_'+tag]=np.vstack((ns,k))
    np.savez_compressed(ROOT/'kernels.npz',**out)
def discrepancy(a,b,ns,k):
    # Mean off-diagonal within each half, minus twice the between-half mean.
    n=ns[a].sum();m=ns[b].sum()
    if min(n,m)<4:return None
    u=(k[a,a].sum()-n)/(n*(n-1));v=(k[b,b].sum()-m)/(m*(m-1))
    w=k[a,b].sum()/(n*m)
    return u+v-2*w
def rows_to_kernel(z,nt,edge):
    counts=np.zeros((nt,26))
    for j,orig in enumerate(sorted(z),1):
        ws,para=z[orig]
        if j>nt:continue
        for w in ws:counts[j-1,ord(w[edge])-97]+=1
    return counts.sum(axis=1),counts@counts.T
def evaluation(src,page,words):
    z=words['ZL3b-n.txt'][page]
    nt=len(z);order=sorted(z)
    if nt<24:return []
    ks={}
    for typ in TYPES+['all']:
        t=src[page+'_'+typ];assert t.shape==(nt+1,nt)
        ks[typ]=(t[0],t[1:])
    for name,d in words.items():
        # For alternate transcriptions do not move counters between physical rows.
        if page not in d or set(d[page])!=set(z):continue
        ks[name+'_first']=rows_to_kernel(d[page],nt,0)
        ks[name+'_last']=rows_to_kernel(d[page],nt,-1)
    def gap(x):
        i=slice(x-12,x);j=slice(x,x+12)
        stats={};hits={}
        for name,(ns,k) in ks.items():
            v=discrepancy(i,j,ns,k)
            if v is not None:stats[name]=rnd(v)
            hits[name]=[int(ns[i].sum()),int(ns[j].sum())]
        keep=[t for t in TYPES if t in stats]
        rec=dict(page=page,after=x,physical_after=order[x-1],para=bool(z[order[x]][1]),tag_count=len(keep),
                 shape=rnd(np.mean([stats[t] for t in keep])) if len(keep)>=3 else None,
                 unconditioned=stats.get('all'),detail=stats,counts=hits)
        for name in words:
            if name+'_first' in stats and name+'_last' in stats:
                rec[name]=rnd((stats[name+'_first']+stats[name+'_last'])/2)
        return rec
    return [gap(x) for x in range(12,nt-11)]
def compare(loc,ctrl,score):
    h=loc.get(score)
    if h is None:return None
    a=[r for r in ctrl if r.get(score) is not None]
    if not a:return None
    v=np.array([r[score] for r in a])
    return dict(score=h,control_windows=len(a),control_pages=len({r['page'] for r in a}),rank=1+int((v>h).sum()),
                equal=int((v==h).sum()),controls_median=rnd(np.median(v)),null_max=rnd(np.max(v)),
                at_least_with_target=rnd((1+int((v>=h).sum()))/(len(a)+1)))
def main():
    if '--build' in sys.argv:generate()
    words={n:cleanwords(transfile(n)) for n in FILES}
    bypage={}
    with np.load(ROOT/'kernels.npz',allow_pickle=False) as src:
        for p in PHOTOS:
            if LOOKUP[p]==20:
                bypage[p]=evaluation(src,p,words)
    chosen=bypage['f115r'][0]
    assert chosen['after']==12
    controls=[x for pg,l in bypage.items() if pg!='f115r' for x in l]
    splits=dict(other_pages_line12=[x for x in controls if x['after']==12],
                other_paragraphs=[x for x in controls if x['para']],within_f115r=bypage['f115r'][1:])
    stats={n:{v:compare(chosen,z,v) for v in ['shape','unconditioned']+list(FILES)} for n,z in splits.items()}
    print(chosen)
    for n,t in stats.items():print(n,t)
    (ROOT/'hand.json').write_text(json.dumps(dict(at_break=chosen,comparisons=stats,all_rows=bypage),indent=1,allow_nan=False)+'\n')
if __name__=='__main__':main()


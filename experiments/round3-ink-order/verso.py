#!/usr/bin/env python3
"""Evaluate confounding by visible green/blue marks on reverse. See VERSO-PLAN.md.
All calculations use native Yale pixels except explicit down-averaging by 8.
Positive calibration: f26r from f26v (Lisa Fagin Davis, 2024), not pigment identity."""
from register import *
def strict(a):
    R,G,B=a.astype('i2').transpose(2,0,1)
    m=(((G>=R+10)&(G-B>10)&(2*G-R-B>15))|((B>=R+10)&(B>G+3)))&((R+G+B)>135)
    return nd.uniform_filter(m.astype('f'),size=5,mode='constant')>=.5
def channels(a):
    h,w=a.shape[:2]
    return a[:h//8*8,:w//8*8].reshape(h//8,8,w//8,8,3).mean((1,3),dtype='f').transpose(2,0,1)
def normav(x,w,s):
    return nd.gaussian_filter(x*w,s)/np.maximum(nd.gaussian_filter(w,s),.001)
def pale(a):
    R,G,B=channels(a)
    Y,X=np.indices(R.shape)
    w=((Y>32)&(Y<432)&(X>30)&(X<290)&(R>140)&(G>115)&(B>88)&(R-G>=-3)&(B-R<=4)).astype('f')
    orig=np.clip(G-R+18,0.,18.)
    # Differences with the local mean discount lighting, parchment tone and stains.
    z=normav(orig,w,1.1)-normav(orig,w,12)
    return z,w
def backmask(b,target):
    R,G,B=channels(b[:,::-1])
    m=(((G-R>=10)&(G-B>10))|((B-R>=10)&(B-G>3)))&((R+G+B)>135)
    h,w=target;M=np.zeros((h,w),'f')
    th,tw=min(h,m.shape[0]),min(w,m.shape[1]);M[:th,:tw]=m[:th,:tw]
    return M
def shift(U,dx,dy):
    return nd.shift(U,(dy,dx),order=0,mode='constant',cval=0.)
def corrgrid(Z,W,U):
    # output[y+h-1,x+w-1]=sum_t Z[t] U[t-(y,x)]
    h,w=W.shape
    def grid(X):
        return signal.fftconvolve(X.astype('d'),U[::-1,::-1].astype('d'))[h-21:h+20,w-21:w+20]
    n=W.sum();d=(Z*W).sum()/n;V=(Z-d)*W
    numer=grid(V)
    k=grid(W).clip(0,n);den=np.sqrt((V*V).sum()*k*(1-k/n))
    out=numer/np.maximum(den,1e-10)
    out[(k<60)|(n-k<60)]=0.
    return out
def relation(a,b):
    Z,W=pale(a);M=backmask(b,Z.shape)
    block=(np.indices(Z.shape)[0]//50%2==0)
    train=corrgrid(Z,W*block,M);test=corrgrid(Z,W*~block,M)
    dy,dx=np.unravel_index(train.argmax(),train.shape)
    if np.max(abs(train))==0:dy=dx=20
    sample=shift(M,int(dx)-20,int(dy)-20)
    d=dict(dx=(int(dx)-20)*8,dy=(int(dy)-20)*8,train=r(train[dy,dx]),test=r(test[dy,dx]),
           test_zero_shift=r(test[20,20]),strong_area=int(M.sum()),n_fit=int((W*block*sample).sum()),
           n_validate=int((W*~block*sample).sum()))
    return d,sample
def guard(mask,sz):
    h,w=sz[:2];g=nd.maximum_filter(mask>0,size=11).repeat(8,0).repeat(8,1)
    q=np.zeros((h,w),bool);q[:g.shape[0],:g.shape[1]]=g
    return q
def compare(s,group):
    return dict(base=study(s,group),closed=study(closed(s),group))
def short(m):
    return {k:{f:e for f,e in v.items() if f in ('actual','displaced','effect','pairs','n')} for k,v in m.items()}
def run():
    tests=['f26r','f26v','f25v','f93v','f93r']
    photos=list(HELD)+[p[:-1]+'v' for p in HELD]
    photographs(tests+photos);names,groups=subset(HELD)
    records={}
    for p,q in [('f26r','f26v'),('f26r','f25v'),('f26r','f93v'),('f93r','f93v')]:
        desc,_=relation(native(p),native(q));print(p,q,desc,flush=True)
        records[p+'_'+q]=desc
    rows={}
    for pg in HELD:
        a=native(pg);vb=pg[:-1]+'v';b=native(vb)
        d,mask=relation(a,b);gd=guard(mask,a.shape);c=color(a);s=strict(a)
        fits=dict(strong=short(compare(s,groups[pg])),remove_reverse=short(compare(c&~gd,groups[pg])),
                  both=short(compare(s&~gd,groups[pg])))
        rows[pg]=dict(verso=vb,source=names[vb]['iiif_image'],sha=names[vb]['sha256'],match=d,
                      removed=r(np.mean(gd)),scores=fits)
        print(pg,d,'removed',rows[pg]['removed'],[v['base']['effect'] for v in fits.values()],flush=True)
        del a,b,s,c,mask,gd
    summary={k:summarize({p:u['scores'][k] for p,u in rows.items()}) for k in fits}
    print(summary)
    (ROOT/'verso.json').write_text(json.dumps(dict(controls=records,items=rows,totals=summary),indent=1,allow_nan=False)+'\n')
if __name__=='__main__':run()


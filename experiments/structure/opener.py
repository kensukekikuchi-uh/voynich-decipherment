#!/usr/bin/env python3
"""Frozen 3-state opener transforms on successive continuing lines.
No claim of a preregistered or physically unused manuscript beyond held-out model folds."""
from positional import *
CYCLE='dqy'
def triple(ls):
    records=[]
    for a,b in zip(ls,ls[1:]):
        if not (cross(a,b) and not a.par and a.words[0] and b.words[0]):continue
        c=a.words[0][0];u=b.words[0][0]
        if c not in CYCLE or u not in CYCLE:continue
        w=b.words[0];body=w[2:] if w.startswith('qo') else w[1:]
        def cl(w,idx):
            return class11(w)[idx] if w else '#'
        records.append((b.folio,b.page,b.hand,CYCLE.index(c),CYCLE.index(u),cl(body,0),cl(body,-1),cl(b.words[1],0) if len(b.words)>1 else '#',cl(w[1:],0)))
    return records
def cv_ll(model,y,fold,alpha=20):
    """Predict a categorical remainder feature under five disjoint folio-number folds."""
    B,N=model.shape;nx=model.max()+1;ny=y.max()+1
    nx=int(nx);ny=int(ny)
    combined=model.astype('int32')*ny+y[None,:]
    def ctab(a):
        return np.bincount((a+np.arange(B,dtype='int32')[:,None]*(nx*ny)).ravel(),minlength=B*nx*ny).reshape(B,nx,ny)
    total=ctab(combined);scores=np.empty((B,N))
    for f in np.unique(fold):
        ids=fold==f
        cx=total-ctab(combined[:,ids])
        p=(np.bincount(y[~ids],minlength=ny)+.5)/((~ids).sum()+ny*.5)
        current=(cx+alpha*p[None,None,:])/(cx.sum(2,keepdims=True)+alpha)
        scores[:,ids]=np.log2(current.reshape(B,nx*ny)[np.arange(B)[:,None],combined[:,ids]])
    return scores
def inv(rows,idx,B=1999,planted=False):
    if idx==7:rows=[x for x in rows if x[idx]!='#']
    n=len(rows);fold=np.array([x[0]%5 for x in rows])
    c=np.array([x[3] for x in rows],dtype=np.int32);u=np.array([x[4] for x in rows],dtype=np.int32)
    y=np.unique([x[idx] for x in rows],return_inverse=True)[1].astype(np.int32)
    rng=np.random.default_rng(654321+idx)
    if planted:y=np.where(rng.random(n)<.25,rng.integers(0,3,n),(u-c)%3).astype(np.int32)
    p=np.tile(c,(B+1,1));g=co.defaultdict(list)
    for j,row in enumerate(rows):g[row[1],row[2],row[4]].append(j)
    movable=0
    for ii in g.values():
        if len(set(c[ii]))>1:
            p[1:,ii]=rng.permuted(p[1:,ii],axis=1)
            movable+=len(ii)
    ubase=cv_ll(u[None,:],y,fold)
    blank=cv_ll(np.zeros_like(u)[None,:],y,fold)
    res={'n':n,'folios':len(set(x[0] for x in rows)),'movable':movable,'surface_gain_vs_erased':round(float((ubase-blank).mean()),6),'surface_loss':round(float(-ubase.mean()),6)}
    for name,F in [('U_minus_C',(u[None,:]-p)%3),('U_plus_C',(u[None,:]+p)%3),('U_and_C',u[None,:]*3+p)]:
        scores=cv_ll(F,y,fold)-ubase
        delta=scores.mean(1);obs=delta[0]
        bf=co.defaultdict(lambda:np.zeros(2))
        for i,row in enumerate(rows):bf[row[0]]+=[scores[0,i],1]
        res[name]=dict(gain_vs_surface=round(float(obs),6),CI_folio=boot(list(bf.values()),rng),expected_permuted=round(float(delta[1:].mean()),6),p_plus=round((int((delta[1:]>=obs-1e-9).sum())+1)/(B+1),6),folds=[round(float(scores[0,fold==j].mean()),6) for j in range(5)])
    return res
def erosion(ls,marker,B=1999,group='page',condition=False):
    # match by page/hand, start-marker, and full EVA length
    # test exact dictionary attestation against all valid interior words from different leaves
    byfold=[co.Counter() for i in range(5)];trainall=co.Counter();inner=[];first=[]
    for l in ls:
        for i,w in enumerate(l.words):
            if not w:continue
            mid=0<i<len(l.words)-1 and l.seps[i-1]==l.seps[i]=='.'
            if mid:
                trainall[w]+=1;byfold[l.folio%5][w]+=1
            if not w.startswith(marker) or len(w)<=len(marker):continue
            if mid:inner.append((l,w))
            elif not i and not l.par and len(l.words)>1 and l.seps[0]=='.':first.append((l,w))
    def features(l,w):
        d=byfold[l.folio%5];body=w[len(marker):]
        whole=trainall[w]-d[w];core=trainall[body]-d[body]
        return np.asarray([float(whole>0),float(core>0),int(core>0)-int(whole>0),math.log2((core+1)/(whole+1))])
    pool=co.defaultdict(lambda:[[],[]])
    for i,src in enumerate([first,inner]):
        for l,w in src:
            k=(l.page if group=='page' else l.quire,l.hand,len(w))
            if condition:
                b=w[len(marker):];k=k+(b[:2] if b.startswith(('ch','sh')) else b[0],)
            pool[k][i].append((l,features(l,w)))
    good=[(x,y) for x,y in pool.values() if x and y]
    total=sum(len(x) for x,y in good)
    if not total:return None
    rng=np.random.default_rng(489603);z=np.zeros((B+1,4));af=[];bf=[];nb=0
    for x,y in good:
        a=np.stack([v for l,v in x]);b=np.stack([v for l,v in y])
        v=np.vstack([a,b]);na=len(a);n=len(v);idx=np.tile(np.arange(n),(B+1,1))
        idx[1:]=rng.permuted(idx[1:],axis=1)
        z+=na*(v[idx[:,:na]].mean(1)-v[idx[:,na:]].mean(1))
        af.append(a.sum(0));bf.append(b.mean(0)*na);nb+=len(b)
    af=np.sum(af,0)/total;bf=np.sum(bf,0)/total
    return dict(openers=total,eligible=len(first),inner=nb,strata=len(good),all_line_head=np.round(np.mean([features(l,w) for l,w in first],axis=0),5).tolist(),matched_line=np.round(af,5).tolist(),matched_inner=np.round(bf,5).tolist(),diff=np.round(af-bf,5).tolist(),p_plus=np.round((((z[1:]>=z[:1]-1e-9).sum(0)+1)/(B+1)),6).tolist())
def main():
    res={}
    for s in ['ZL','IT']:
        ls=align(s);rows=triple(align(s,compounds=True));t={};res[s]=t
        for name,idx in [('head_after_d_qo_y',5),('end_after_d_qo_y',6),('next_word_start',7),('head_after_d_q_y',8)]:
            t[name]=inv(rows,idx)
            print(s,name,t[name])
        if s=='ZL':t['planted']=inv(rows,5,planted=True)
        t['erosion']={}
        for group in ['page','quire']:
            for m in ['d','q','y','qo']:
                t['erosion'][group+'_'+m]=erosion(ls,m,group=group)
                print(s,group,m,t['erosion'][group+'_'+m])
        (HERE/'opener.json').write_text(json.dumps(res,indent=2)+'\n')
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Predict only a masked, reversible prefix for a fixed residual word.
No deletion is free in this experiment. Previous-line factors fixed at toy() weights.
The same masked base has the same support within each permutation block."""
from conditioned import *
def test(ls,fam,B=3999):
    tags=['','d','y'] if fam=='bench' else ['','qo','o','y']
    ids=[];base=[];marker=[];hands=[];gg=co.defaultdict(list)
    for i,l in enumerate(ls):
        if not i or not cross(ls[i-1],l) or ls[i-1].par or not ls[i-1].words[0] or not l.words[0]:continue
        a,b=family(l.words[0],fam)
        if b=='#':continue
        assert (a+b)==l.words[0]
        gg[(l.page,l.hand,b)].append(len(ids))
        ids.append(i);base.append(b);marker.append(tags.index(a));hands.append(l.hand)
    n=len(ids);k=len(tags);rows=np.arange(n)
    fold=np.array([ls[i].folio%5 for i in ids]);marker=np.asarray(marker,dtype='int8')
    # Held-out prior: base given to decoder, fit 3 levels by hierarchical smoothing:
    # leading consonant -> hand + leading consonant -> hand + whole base. Fold labels kept disjoint.
    prior=np.empty((n,k))
    for j in range(5):
        c=co.defaultdict(lambda:np.zeros(k))
        def contexts(i):
            return [(base[i][0],),(hands[i],base[i][0]),(hands[i],base[i])]
        for z in rows[fold!=j]:
            for v in contexts(z):c[v][marker[z]]+=1
        for z in rows[fold==j]:
            p=np.full(k,1/k)
            for v,s in zip(contexts(z),(k*.5,10,5)):
                p=(c[v]+s*p)/(c[v].sum()+s)
            prior[z]=p
    pred=np.array([[ord((tag+b)[0])-97 for tag in tags] for b in base],dtype='int8')
    prev=np.array([ord(ls[i-1].words[0][0])-97 for i in ids],dtype='int8')
    rng=np.random.default_rng(741722)
    labels=np.tile(marker,(B+1,1));movable=[]
    for g in gg.values():
        if len(set(marker[g]))>1:
            labels[1:,g]=rng.permuted(labels[1:,g],axis=1);movable+=g
    prevmat=np.tile(prev,(B+1,1));loc={i:j for j,i in enumerate(ids)}
    for j,i in enumerate(ids):
        if i-1 in loc:
            m=loc[i-1];prevmat[:,j]=pred[m,labels[:,m]]
    assert np.all(prevmat[0]==prev)
    # The prior is unchanged under permutation because a whole page belongs to one fold,
    # and exact hand + base counts in each fold are preserved.
    x=np.arange(26)[:,None,None];y=pred[None,:,:]
    f=((x==3)&(y==16))|((x==16)&(y==24))|((x==24)&(y==3))
    b=((x==16)&(y==3))|((x==24)&(y==16))|((x==3)&(y==24))
    result=dict(n=n,variable=len(movable),n_folios=len(set(ls[i].folio for i in ids)))
    old=np.zeros(n)
    d0=np.log2(prior[rows,marker])
    result['loss_baseline']=round(float(-d0.mean()),5);result['accuracy_baseline']=round(float((prior.argmax(1)==marker).mean()),5)
    none=np.zeros((B+1,n),dtype='float32')
    for name,w in [('norepeat',np.where(x==y,.5,1.)),('both',np.where(x==y,.5,np.where(f,1.3,np.where(b,.8,1.))))]:
        weighted=prior[None,:,:]*w;weighted/=weighted.sum(2,keepdims=True)
        ratio=np.log2(weighted/prior[None,:])
        gain=ratio[prevmat,rows,labels]
        result[name]=dict(test=summary(gain.mean(1)),loss=round(float(-np.log2(weighted[prev,rows,marker]).mean()),5),accuracy=round(float((weighted[prev,rows].argmax(1)==marker).mean()),5))
        if name=='both':result['extra_cycle']=dict(test=summary((gain-none).mean(1)))
        for tag,u in [(name,gain)]+([('extra_cycle',gain-none)] if name=='both' else []):
            bf=co.defaultdict(lambda:np.zeros(2))
            for j,i in enumerate(ids):bf[ls[i].folio]+=[u[0,j],1]
            result[tag]['CI_folio']=boot(list(bf.values()),rng)
            result[tag]['movable_only']=summary(u[:,movable].mean(1))
            result[tag]['folds']=[round(float(u[0,fold==j].mean()),5) for j in range(5)]
        none=gain
    return result
def main():
    data={}
    for s in ('ZL','IT','RF','VT'):
        ls=align(s);r={}
        for fam in ('kt','bench'):
            a=test(ls,fam)
            print(s,fam,a['n'],a['loss_baseline'],a['accuracy_baseline'],a['both']['loss'],a['both']['accuracy'])
            for t in ['norepeat','both','extra_cycle']:print(t,a[t]['test'],a[t]['CI_folio'],a[t]['folds'],a[t]['movable_only'])
            r[fam]=a
        data[s]=r
    (HERE/'prefix_predict.json').write_text(json.dumps(data,indent=2)+'\n')
if __name__=='__main__':main()

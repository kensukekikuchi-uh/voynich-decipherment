#!/usr/bin/env python3
"""Frozen splits: age/genre/reading unknown. Detect spacing and ink connectivity, not sounds."""
from prepare import *
import numpy as np
import collections as co,json
from scipy.special import expit
from scipy.stats import rankdata
HOLD=sorted({int(re.match(r'f(\d+)',s)[1]) for s in SHEETS})
PILOT=[1,76,111]
def load():
    with np.load(HERE/'ink_features.npz',allow_pickle=False) as d:
        return d['points'],json.loads(d['blind'].item()),json.loads(d['counts'].item())
def rn(x):return round(float(x),6)
def counts(z):
    return dict(n=len(z),pages=len(np.unique(z['page'])),leaves=len(np.unique(z['folio'])),hands={h:int((z['hand']==h).sum()) for h in sorted(set(z['hand']))})
def boot(v,f,seed=42):
    u,g=np.unique(f,return_inverse=True)
    if len(u)<2:return None
    n=np.bincount(g);s=np.bincount(g,weights=v.astype('f8'))
    idx=np.random.default_rng(seed).integers(len(u),size=(4000,len(u)))
    t=s[idx].sum(1)/n[idx].sum(1)
    return np.round(np.percentile(t,[2.5,97.5]),6).tolist()
def features(a,k):
    return np.column_stack((np.ones(len(a)),np.log1p(6*a[k+'_gap']),np.log1p(6*a[k+'_weak']),
                            a[k+'_bridge'],a[k+'_span'])).astype('f8')
def fit(x,y):
    b=np.zeros(x.shape[1]);pen=np.ones(len(b));pen[0]=.01
    for step in range(50):
        p=expit(x@b)
        g=x.T@(p-y)+pen*b;h=x.T@((p*(1-p))[:,None]*x)+np.diag(pen)
        delta=np.linalg.solve(h,g);b-=delta
        if max(abs(delta))<1e-7:return b
    raise RuntimeError('No convergence')
def auc(y,p):
    s=y.sum();n=len(y)
    if s in (0,n):return None
    return rn(((rankdata(p)*y).sum()-s*(s+1)/2)/(s*(n-s)))
def score(z,actual,p,p0):
    y=z[actual].astype('f8');assert np.isin(y,[0,1]).all()
    p=np.clip(np.broadcast_to(p,len(y)),.000001,.999999)
    p0=np.clip(np.broadcast_to(p0,len(y)),.000001,.999999)
    def loss(v):return -np.log2(np.where(y,v,1-v))
    diff=loss(p0)-loss(p);bins=np.minimum((p*5).astype(int),4)
    tp=int(((p>=.5)&(y==1)).sum());fp=int(((p>=.5)&(y==0)).sum())
    fn=int(((p<.5)&(y==1)).sum());tn=len(z)-tp-fp-fn
    return dict(**counts(z),split=int(y.sum()),TP_FP_FN_TN=[tp,fp,fn,tn],
                f1=rn(2*tp/max(1,2*tp+fp+fn)),accuracy=rn((tp+tn)/len(y)),
                auc=auc(y,p),baseline_auc=auc(y,p0),loss=rn(loss(p).mean()),baseline_loss=rn(loss(p0).mean()),
                gain=rn(diff.mean()),CI_leaf=boot(diff,z['folio']),brier=rn(np.mean((p-y)**2)),baseline_brier=rn(np.mean((p0-y)**2)),
                calibration=[[int(i),int((bins==i).sum()),rn(p[bins==i].mean()),rn(y[bins==i].mean())] for i in np.unique(bins)])
def bypage(z,actual,p):
    pairs=[]
    for f in sorted(set(z['page'])):
        t=z['page']==f;s=p[t];y=z[actual][t];a=s[y==1];b=s[y==0]
        if not len(a) or not len(b):continue
        w=a[:,None]-b[None,:]
        pairs.append((str(f),rn(np.mean((w>0)+.5*(w==0))),w.size))
    vals=np.asarray([v for f,v,n in pairs]);ns=np.asarray([n for f,v,n in pairs])
    if not len(vals):return None
    idx=np.random.default_rng(3486).integers(len(vals),size=(4000,len(vals)))
    return dict(pages=len(pairs),pairs=int(ns.sum()),pooled=rn(np.average(vals,weights=ns)),
                equal_page=rn(vals.mean()),CI_page=np.round(np.percentile(vals[idx].mean(1),[2.5,97.5]),6).tolist(),
                per_page=pairs)
def score_uncertain(a,test,k,reader):
    tr=a[(a['zl']==2)&np.isin(a[reader],[0,1])];te=test[(test['zl']==2)&np.isin(test[reader],[0,1])]
    if min(len(tr),len(te))<10 or len(set(tr[reader]))<2:return None
    y=tr[reader].astype('f8');x=features(tr,'mask');b=fit(x,y)
    p=expit(features(te,k)@b);prior=y.mean()
    out=dict(training=counts(tr),training_positive=int(y.sum()),intercept_gap_soft_bridge_span=np.round(b,6).tolist(),
             heldout=score(te,reader,p,prior),within_page=bypage(te,reader,p))
    # Lexical benchmark: the two transcription symbols adjacent to this site only.
    # Beta prior, strength 8, centered on the global training split rate.
    lab=co.defaultdict(lambda:[8*prior,8.])
    for glyph,t in zip(tr['pair'],y):lab[glyph][0]+=t;lab[glyph][1]+=1
    q=np.array([lab[g][0]/lab[g][1] for g in te['pair']])
    out['glyph_pair_only']=score(te,reader,q,prior)
    out['ink_vs_pair']=score(te,reader,p,q)
    whole=te['whole' if reader=='it' else 'rfwhole']==1
    if whole.sum()>10:out['identical_line_reading']=score(te[whole],reader,p[whole],prior)
    return out
def folds_ambiguous(a,reader):
    u=a[(a['zl']==2)&np.isin(a[reader],[0,1])]
    y=u[reader];p=np.zeros(len(y));p0=p.copy();x=features(u,'mask')
    for f in range(5):
        te=(u['folio']%5)==f;b=fit(x[~te],y[~te])
        p[te]=expit(x[te]@b);p0[te]=y[~te].mean()
    return score(u,reader,p,p0)
def blind(train,allgaps):
    tr=train[np.isin(train['zl'],[0,1])];width=tr['mask_gap'];y=tr['zl']==1
    def f1(tp,fp,fn):return 2*tp/max(1,2*tp+fp+fn)
    def score_thr(t):
        p=(width>=t)
        return f1((y&p).sum(),(~y&p).sum(),(y&~p).sum())
    ts=np.arange(.05,1.051,.025);best=float(max(ts,key=score_thr))
    out={'mask_threshold':rn(best),'train_proxy_f1':rn(score_thr(best))}
    for name,keep in [('test',False),('pilot',True)]:
        blocks=[];exact=0;cases=[]
        for loc,f,n,d,peaks in allgaps:
            if (f in PILOT)!=keep:continue
            active=[(i,hit) for g,i,hit in peaks if g>=best]
            m=len({i for i,h in active if h})
            blocks.append((m,len(active)-m,n-m))
            if m==n==len(active):exact+=1
            cases.append((loc,n,m,len(active)))
        tp,fp,fn=map(int,np.sum(blocks,0));out[name]=dict(lines=len(blocks),exact=exact,
            leaves=len({q[0].split('.')[0] for q in cases}),tp=tp,fp=fp,fn=fn,
            recall=rn(tp/(tp+fn)),precision=rn(tp/(tp+fp)),f1=rn(f1(tp,fp,fn)),by_line=cases)
    return out
def run_gaps(a,train,test,allgaps):
    k=['raw','dark','light','mask']
    tr=train[np.isin(train['zl'],[0,1])];b=fit(features(tr,'mask'),tr['zl'])
    out={'training':counts(tr),'intercept_gap_soft_bridge_span':np.round(b,6).tolist()}
    for medium in k:
        r={}
        for actual in ('it','zl','rf'):
            v=test[(test['zl']<=1)&np.isin(test[actual],[0,1])]
            r[actual]=score(v,actual,expit(features(v,medium)@b),tr['zl'].mean())
        r['uncertain_IT']=score_uncertain(train,test,medium,'it')
        r['uncertain_RF']=score_uncertain(train,test,medium,'rf')
        out[medium]=r
    out['blind']=blind(train,allgaps)
    out['all_mask_crossfit']={reader:folds_ambiguous(a,reader) for reader in ['it','rf']}
    return out
def linked(a):
    # Each pair checked within this SAME token. No position spanning a lost match is linked.
    ok=(a['j'][:-1]==0)&(a['j'][1:]==1)&(a['zl'][:-1]==0)&(a['zl'][1:]==0)
    for t in ('page','no','word'):ok&=(a[t][:-1]==a[t][1:])
    ij=np.where(ok)[0]
    assert all(x[:2]==p and x[1:]==q for x,p,q in zip(a['pre'][ij],a['pair'][ij],a['pair'][ij+1]))
    return ij
def matched(a,ij,f):
    if not len(ij):return None
    x=a[f][ij].astype(float);y=a[f][ij+1].astype(float);assert (np.minimum(x,y)>=0).all()
    z=a['folio'][ij]
    return dict(n=len(ij),leaves=len(np.unique(z)),first=int(x.sum()),second=int(y.sum()),both=int((x*y).sum()),
                neither=int(((1-x)*(1-y)).sum()),delta=rn((x-y).mean()),CI_leaf=boot(x-y,z),
                leaf_positive=int(sum((x[z==q]-y[z==q]).mean()>0 for q in np.unique(z))))
def discovery(a,trainidx,testidx):
    # Only the non-photo leaves are used to select. Screen all first pairs represented
    # by >=100 word onsets. Freeze a simple 60% connection / +30 pp contrast rule.
    choice={};models={}
    for pair,n in sorted(co.Counter(a['pair'][trainidx]).items()):
        if n<100:continue
        i=trainidx[a['pair'][trainidx]==pair]
        r=matched(a,i,'mask_bridge')
        keep=r['first']/len(i)>=.60 and r['delta']>.30
        if keep:choice[pair]=n
        models[pair]={'training':r,'passes':keep}
    agree=(a['it'][testidx]==0)&(a['it'][testidx+1]==0)&(a['rf'][testidx]==0)&(a['rf'][testidx+1]==0)
    confirm=testidx[agree]
    for pair,result in models.items():
        i=confirm[a['pair'][confirm]==pair]
        result['confirmation']=matched(a,i,'raw_bridge')
    tests={}
    for name in list(choice)+['qok','qot','qol','cho','she','che','dai','ckh','cth','oke','aii']:
        def filter(idx):
            field='pair' if len(name)==2 else 'pre'
            return idx[a[field][idx]==name]
        j=filter(confirm);b=filter(trainidx);u=filter(testidx)
        if not len(j):continue
        gap=a['d'][j]/a['d'][j+1];eq=j[(gap>=.8)&(gap<=1.25)]
        r=dict(train_mask=matched(a,b,'mask_bridge'),test_all=matched(a,u,'raw_bridge'),
            test_three_readings=matched(a,j,'raw_bridge'),test_width_matched=matched(a,eq,'raw_bridge'),
            test_span_relaxed=matched(a,j,'raw_span'),test_dark=matched(a,j,'dark_bridge'),
            test_light=matched(a,j,'light_bridge'),test_mask=matched(a,j,'mask_bridge'))
        r['by_hand']={str(h):matched(a,j[a['hand'][j]==h],'raw_bridge') for h in sorted(set(a['hand'][j]))}
        r['owner_photo']=matched(a,u[a['owner'][u]==1],'raw_bridge')
        tests[name]=r
    # Transfer the frozen word-onset candidates to other positions: require both links
    # inside the same ZL token and agreement on both sites in IT and RF. A comma
    # *before* this triple may exist; the word index is the Allen-compatible one.
    internal={}
    ok=(a['j'][:-1]>0)&(a['j'][1:]==a['j'][:-1]+1)
    for key in ('page','no','word'):ok&=a[key][:-1]==a[key][1:]
    for key in ('it','rf','zl'):ok&=(a[key][:-1]==0)&(a[key][1:]==0)
    for pair in choice:
        i=np.flatnonzero(ok&(a['pair'][:-1]==pair))
        ih=i[(a['raw_gap'][i]>=0)&~np.isin(a['folio'][i],PILOT)]
        il=i[~np.isin(a['folio'][i],HOLD)]
        internal[pair]=dict(train_mask=matched(a,il,'mask_bridge'),test_three_readings=matched(a,ih,'raw_bridge'))
    # A competing, equally simple explanation is that q links right regardless
    # of its follower. Do not condition on triple length for this descriptive check.
    qright={}
    for label,cond,key in [('training',~np.isin(a['folio'],HOLD),'mask_bridge'),
                           ('test',(a['raw_gap']>=0)&~np.isin(a['folio'],PILOT),'raw_bridge')]:
        ix=cond&(a['zl']==0)&np.char.startswith(a['pair'],'q')
        qright[label]={}
        for name,t in [('qo',a['pair']=='qo'),('other',a['pair']!='qo')]:
            scope=a[ix&t]
            qright[label][name]=dict(n=len(scope),linked=int(scope[key].sum()),pairs=dict(co.Counter(scope['pair'].tolist())))
    return dict(selection={str(k):int(v) for k,v in choice.items()},discovery=models,tests=tests,internal=internal,qright=qright)
def calibration(a,holdtest):
    out={}
    for t,keep in [('all_photographs',a['raw_gap']>=0),('nonpilot',holdtest),
                   ('human_photographs',(a['raw_gap']>=0)&(a['owner']==1)),
                   ('human_nonpilot',holdtest&(a['owner']==1))]:
        x=a[keep];u,j=np.unique(np.char.add(np.char.add(x['page'],'.'),x['no'].astype(str)),return_index=True)
        q={**counts(x),'lines':len(u),'line_dice_quartiles':np.round(np.percentile(x['dice'][j],[25,50,75]),4).tolist()}
        for var in ('mask','raw','dark','light'):
            v={}
            for b,n in [(1,'definite_space'),(0,'interior'),(2,'uncertain')]:
                h=x[x['zl']==b]
                if not len(h):continue
                v[n]=dict(n=len(h),bridge=rn(h[var+'_bridge'].mean()),
                          gap_median=rn(np.median(h[var+'_gap'])),weak_median=rn(np.median(h[var+'_weak'])))
            q[var]=v
        out[t]=q
    return out
def main():
    a,blind,cnt=load();it=a['it'];z=a['zl']
    tr=~np.isin(a['folio'],HOLD);te=(a['raw_gap']>=0)&~np.isin(a['folio'],PILOT)
    jj=linked(a);assert not set(a['folio'][tr])&set(a['folio'][te])
    meta={'controls':cnt,'all':counts(a),'training':counts(a[tr]),'validation':counts(a[te]),
          'heldout_ids':HOLD,'pilot_excluded':PILOT,'start_pairs_train':int(tr[jj].sum()),'start_pairs_test':int(te[jj].sum())}
    links=discovery(a,jj[tr[jj]],jj[te[jj]])
    gaps=run_gaps(a,a[tr],a[te],blind)
    qual=calibration(a,te)
    out=dict(scope=meta,spacing=gaps,connectivity=links,quality=qual)
    (HERE/'results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
    print(meta,flush=True)
    print('selected',links['selection'])
    for t,d in links['tests'].items():
        print(t,d['test_three_readings'],'width-matched',d['test_width_matched'])
    for medium in ['mask','raw','dark','light']:
        print(medium,'transfer',gaps[medium]['it'])
        print(medium,'uncertain',gaps[medium]['uncertain_IT']['heldout'])
    print('blind',[(k,v) for k,v in gaps['blind']['test'].items() if k!='by_line'])
    print('calibration',qual['nonpilot'])
if __name__=='__main__':main()


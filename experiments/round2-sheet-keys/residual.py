"""Triggered falsification tests. Preserve original source keys and independent test geometry.
Center prediction loss by the exact product of observed triples and observed successor
frequencies within each *same target run*. Also test cross-side key compatibility.
An exchange here need not make a new valid string; this is a conditional score, not a text simulator.
"""
from trial import *
from score import summarize,perm as exact_perm
def centered(group,obs,starts,z):
    left=z['left'];right=z['right']
    k=np.asarray([[ALPH.index(c)for c in group['keys'][p]['best']]for p in left],np.int32)
    m=len(left);mat=np.zeros((m,m));expect=np.zeros_like(mat)
    n=len(starts[right[0]]);able=0;changed=0
    for j,p in enumerate(right):
        xt=encode_indices([obs[p][idx][b:b+4] for idx,b in starts[p]])
        row=[idx for idx,b in starts[p]];assert len(xt)==len(row)==n
        mapped=k[:,xt]
        orig=-EXTERNAL[tuple(np.moveaxis(mapped,-1,0))]
        mat[:,j]=orig.mean(axis=1)
        for rid in set(row):
            ix=np.where(np.array(row)==rid)[0];d=len(ix)
            t=mapped[:,ix,:]
            gram=-EXTERNAL[tuple(np.moveaxis(t[:,:,:3],-1,0))]
            h=np.bincount(xt[ix,-1],minlength=23)
            v=h[np.argsort(k,axis=1)]/d
            mu=(gram.sum(axis=1)*v).sum(axis=1)
            assert np.allclose(v.sum(axis=1),1)
            if d<=8:
                brute=-EXTERNAL[t[:,:,None,0],t[:,:,None,1],t[:,:,None,2],t[:,None,:,3]].mean(axis=(1,2))*d
                assert np.allclose(mu,brute)
            if np.count_nonzero(h)>1:able+=d
            changed+=d-float(np.sum(h**2))/d
            expect[:,j]+=mu/n
    return mat,expect,able,changed
def cross(a,b):
    bypair={(g['design']['quire'],g['design']['hand_topic_currier']):g for g in b['groups']}
    maps=[];pairs=[];values=[]
    for g in a['groups']:
        da=g['design'];stratum=(da['quire'],da['hand_topic_currier'])
        if stratum not in bypair:continue
        other=bypair[stratum];db=other['design']
        core=[p for p in da['left']if p[:-1]+'r' in db['left']]
        if len(core)<2:continue
        opposite=[p[:-1]+'r'for p in core]
        # Uniform every symbol, incl. absent signs, then frequency restricted version below.
        u=np.asarray([[ALPH.index(c)for c in g['keys'][p]['best']]for p in core])
        v=np.asarray([[ALPH.index(c)for c in other['keys'][p]['best']]for p in opposite])
        sim=(u[:,None,:]==v[None,:,:]).mean(axis=2)
        maps.append(1-sim);values.append(dict(pages=core,similarity=sim.tolist()))
        pairs.extend(core)
    n=len(pairs);q=[1-r for r in maps]
    correct=float(sum(z.trace()for z in q)/n)
    alt=float(sum((z.sum()-z.trace())/(len(z)-1)for z in q)/n)
    return dict(pairs=n,matched=correct,alternative=alt,gain=correct-alt,permutation=exact_perm(maps),detail=values)
def analyze():
    out={};saved={}
    for mode,offset in [('inner',220000),('outer',270000),('unused',320000)]:
        models=json.loads((D/(mode+'.json')).read_text());out[mode]={};saved[mode]=models
        pages,strata,brief=plan(mode)
        for cat,t in models.items():
            obs,gold,secrets,meta=fake(pages,strata,mode,cat,control_text('la'),offset)
            assert meta==t['synthetic']
            gs=[];active=Counter();moves=Counter()
            for group,(z,train,score,edge,novel)in zip(t['groups'],strata):
                g=dict(design=z)
                for tag,starts in [('whole',score),('novel',novel),('boundary',edge)]:
                    if tag not in group:continue
                    mat,expect,able,changed=centered(group,obs,starts,z)
                    assert np.max(np.abs(mat-np.asarray(group[tag]['matrix'])))<1e-10
                    g[tag]=dict(n=group[tag]['n'],key_stability=group[tag]['key_stability'],
                                matrix=(mat-expect).tolist(),null=expect.tolist())
                    active[tag]+=able;moves[tag]+=changed
                gs.append(g)
            summary={}
            for k in ['whole','novel','boundary']:
                transfer=summarize(gs,k);transfer['variable_fraction']=active[k]/transfer['windows']
                transfer['mean_fraction_next_changed']=moves[k]/transfer['windows'];summary[k]=transfer
            out[mode][cat]=dict(summary=summary,adjustment=gs)
            print(mode,cat,[(tag,round(z['gain'],5),round(z['permutation']['p_better_or_equal'],6))for tag,z in summary.items()])
    out['cross']={}
    for cat in CATS:
        v=cross(saved['inner'][cat],saved['outer'][cat]);out['cross'][cat]=v
        print('cross',cat,v['pairs'],v['matched'],v['alternative'],v['permutation']['p_better_or_equal'])
    write(D/'residual.json',out)
if __name__=='__main__':analyze()

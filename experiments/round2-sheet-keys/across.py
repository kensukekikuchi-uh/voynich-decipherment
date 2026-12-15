"""Cross-side transfer of the frozen interior and exterior keys.
Restrict paired sets to the same physical sheets on both sides; do not treat
the two sides as independent observations. Use one joint permutation of sheets.
"""
from residual import *
def score_both():
    data={}
    for mode,offset in [('inner',220000),('outer',270000)]:
        models=json.loads((D/(mode+'.json')).read_text())
        pages,strata,brief=plan(mode)
        data[mode]={case:{} for case in CATS}
        for case in CATS:
            obs,gold,secrets,meta=fake(pages,strata,mode,case,control_text('la'),offset)
            for group,(z,train,score,edge,novel)in zip(models[case]['groups'],strata):
                idx=z['quire'],z['hand_topic_currier']
                data[mode][case][idx]=dict(records=group,design=z,score=score,edge=edge,
                                           obs=obs,gold=gold)
    return data
def agg(mats):
    n=sum(len(m)for m in mats)
    d=float(sum(m.trace()for m in mats)/n)
    alt=float(sum((m.sum()-m.trace())/(len(m)-1)for m in mats)/n)
    return dict(pairs=n,matched=d,alternative=alt,gain=alt-d,permutation=exact_perm(mats))
def cross_scores(data,case):
    inner=data['inner'][case];outer=data['outer'][case];out={}
    for signal in ['whole','boundary']:
        bytype=defaultdict(list);adjusted=defaultdict(list);acc=defaultdict(list)
        records=[]
        for idx in sorted(set(inner)&set(outer)):
            a=inner[idx]['design'];b=outer[idx]['design']
            overlap=[p[:-1] for p in a['left']if p[:-1]+'r' in b['left']]
            if len(overlap)<2:continue
            record={'sheet_left':overlap,'detail':{}}
            for source,st in [('i',inner),('o',outer)]:
                for target,tt in [('i',inner),('o',outer)]:
                    u=st[idx];v=tt[idx]
                    left=[p+('v'if source=='i'else 'r')for p in overlap]
                    mine=[p+('v'if target=='i'else 'r')for p in overlap]
                    right=[v['design']['right'][v['design']['left'].index(p)]for p in mine]
                    z=dict(left=left,right=right)
                    keys=u['records']['keys'];obs=v['obs']
                    samples=v['score'if signal=='whole'else'edge']
                    starts={p:samples[p]for p in right}
                    m,e,_,_=centered(dict(keys=keys),obs,starts,z)
                    grid=grids(keys,obs,starts,z,v['gold'])
                    assert np.max(np.abs(m-grid['matrix']))<1e-10
                    if source==target:
                        old=v['records'][signal]['matrix']
                        ix=[v['design']['left'].index(p)for p in left]
                        assert np.allclose(m,np.asarray(old)[np.ix_(ix,ix)])
                    pair=source+target
                    bytype[pair].append(m);adjusted[pair].append(m-e)
                    stored={'matrix':m.tolist(),'residual':(m-e).tolist()}
                    if 'accuracy'in grid:
                        stored['accuracy']=grid['accuracy']
                        acc[pair].append(1-np.asarray(grid['accuracy']))
                    record['detail'][pair]=stored
            records.append(record)
        summary={}
        for field,table in [('raw',bytype),('residual',adjusted),('errors',acc)]:
            if not table:continue
            dest={}
            same=[(p+q)/2 for p,q in zip(table['ii'],table['oo'])]
            across=[(p+q)/2 for p,q in zip(table['io'],table['oi'])]
            dest['same']=agg(same);dest['across']=agg(across)
            dest['all']=agg([(p+q)/2 for p,q in zip(same,across)])
            dest['same_minus_across_gain']=dest['same']['gain']-dest['across']['gain']
            summary[field]=dest
        out[signal]={'summary':summary,'groups':records}
        print(case,signal,[(field,k,round(r['gain'],5),round(r['permutation']['p_better_or_equal'],6))
           for field,v in summary.items() for k,r in v.items() if k in ('same','across')])
    return out
if __name__=='__main__':
    data=score_both()
    write(D/'across.json',{case:cross_scores(data,case)for case in CATS})


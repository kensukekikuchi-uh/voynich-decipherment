"""Optimistic calibration only: inject complete source contexts."""
from transfer import *
from itertools import chain
def stat(data):
    p=[1];x=0;w=0
    for actual,pr in data:
        p=polyprod(p,perm(actual,pr))
        x+=sum(a==b for a,b in zip(actual,pr))
        w+=sum(y is not None for y in pr)
    assert p[x]>0
    return x,w,sum(p[x:]),sum(p)
def scenarios(rr,method,seed,reps,denom):
    bins,_=groups(rr,*method)
    rng=np.random.default_rng(seed);rows=[];copyable=0;unambiguous=0;fullmatch=0
    for trials,src in bins:
        ctx=matches(src);# donor records on other sheets only
        truth=[a.x for a in trials]
        old=[choose(ctx,a.left,a.right)[0]for a in trials]
        replace=[];pools={}
        for x,xx in src.items():
            pools[x]=[choose(ctx,t.left,t.right)[0]for t in xx]
            assert all(u is None or u==x for u in pools[x])
        for a in trials:
            choices=pools[a.x];replace.append(choices)
            copyable+=int(any(choices));unambiguous+=int(all(choices))
            fullmatch+=int(choose(ctx,a.left,a.right)[1]==3)
        rows.append((truth,old,replace))
    n=sum(len(t)for t,o,r in rows)
    out=dict(seed=seed,replicates=reps,n=n,at_least_one_unique_source_context=copyable,all_sources_unique=unambiguous,
             observed_with_either_true_or_false_exact_two_flank_source=fullmatch,strict_one_sided_threshold='1/'+str(denom))
    obs=stat([(t,o)for t,o,r in rows])
    out['raw_correct']=obs[0];out['tests']=[]
    for frac in [.1,.25,.5,1.]:
        target=int(frac*n+.5)
        detected=[];hits=[];assigned=[]
        for j in range(reps):
            mask=rng.permutation(n)<target
            offset=0;data=[]
            for true,old,pools in rows:
                pr=[bag[int(rng.integers(len(bag)))]if mask[offset+k]else old[k]for k,bag in enumerate(pools)]
                data.append((true,pr));offset+=len(true)
            x,w,num,den=stat(data)
            detected.append(num*denom<den)
            hits.append(x);assigned.append(w)
        out['tests'].append(dict(fraction=frac,target=target,correct=sum(hits)/reps,assigned=sum(assigned)/reps,
            n_pass=int(sum(detected)),detect=sum(detected)/reps))
    return out
if __name__=='__main__':
    z={}
    for i,c in enumerate(['F292','ZL3b-n.txt']):
        rr=get(Path(sys.argv[1]),c);z[c]={}
        for j,m in enumerate(['SJ','SB','JB']):
            y=scenarios(rr,m,85233+10*i+j,600,20 if i==0 else 60);z[c][m]=y
            print(c,m,y['n'],y['at_least_one_unique_source_context'],y['observed_with_either_true_or_false_exact_two_flank_source'],
                  [u['n_pass']for u in y['tests']],flush=True)
    (Path(sys.argv[2])/'injection.json').write_text(json.dumps(z,indent=2,sort_keys=True)+'\n')

"""Post-primary calibration: hold every individual run's full vocabulary and both ends fixed.
Shuffle only its inner whole words. Layout and decoder paths untouched; no training repeated on shuffles.
"""
from score import *
def lane_template(rows,section):
    train,pick,_,edges,owner,meta=templates(rows,section,'position')
    groups=[]
    n=0
    for ix in pick:
        for line in (rows[ix].a,rows[ix].b):
            groups.extend([[n],list(range(n+1,n+len(line)-1)),[n+len(line)-1]])
            n+=len(line)
    assert n==meta['test_words']and min(map(len,groups))>=1
    perm=np.tile(np.arange(n,dtype=np.int16),(REPS+1,1))
    rng=np.random.default_rng(88542+ord(section))
    for group in groups:
        if len(group)==1:continue
        ids=np.array(group,dtype=np.int16)
        choice=ids[np.argsort(rng.random((REPS,len(ids))),axis=1)]
        assert np.all(np.sort(choice,axis=1)==ids)
        perm[1:,ids]=choice
    meta.update(group_sizes=dict(sorted(Counter(map(len,groups)).items())),
                slot_movement=float((perm[1:]!=perm[0]).mean()),
                permutation_digest=hashlib.sha256(perm.tobytes()).hexdigest())
    return train,pick,perm,edges,owner,meta
if __name__=='__main__':
    rows,_=strips();check(rows)
    trials={s:lane_template(rows,s)for s in 'BS'}
    out={};original=json.loads((D/'tests.json').read_text())
    for src,case,words in fixtures(rows):
        name=src+'_'+case
        out[name]={s:score(rows,words,t)for s,t in trials.items()}
        for s,q in out[name].items():
            assert abs(q['primary']['observed']-original[name]['position'][s]['primary']['observed'])<1e-10
        print(name,[(s,round(z['primary']['excess'],5),z['primary']['p_lower'],z['primary']['p_upper'],round(z['moved'],4))for s,z in out[name].items()],flush=True)
    dump(out,'lane.json')

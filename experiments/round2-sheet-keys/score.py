"""Exact conditional permutation rank of physical-pair loss. No decoder dependencies."""
from pathlib import Path
from statistics import mean
import json,math,itertools,numpy as np
D=Path(__file__).resolve().parent
SCALE=10**9
def perm(matrices):
    # Minimize mean loss over a uniformly random reassignment within each stratum.
    # Round individual cells to integer nanobits before exact counting.
    draws=[];obs=0;expected=0;var=0;n=0
    for m in matrices:
        q=len(m);u=np.rint(m*SCALE).astype(np.int64)
        ps=np.array(list(itertools.permutations(range(q))))
        outcomes=np.sort(u[np.arange(q)[None,:],ps].sum(axis=1))
        obs+=int(u.trace());expected+=float(outcomes.mean());var+=float(outcomes.var());n+=q
        draws.append(outcomes)
    halves=[np.zeros(1,dtype=np.int64),np.zeros(1,dtype=np.int64)]
    for arr in sorted(draws,key=len,reverse=True):
        part=0 if len(halves[0])<=len(halves[1])else 1
        halves[part]=(halves[part][:,None]+arr[None,:]).ravel()
    a,b=halves;b.sort();N=int(len(a)*len(b))
    lower=int(np.searchsorted(b,obs-a,side='left').sum())
    tieplus=int(np.searchsorted(b,obs-a,side='right').sum())
    assert 0<=lower<tieplus<=N
    return dict(assignments=N,strictly_better=lower,equal=tieplus-lower,p_better_or_equal=tieplus/N,
        null_mean=expected/(n*SCALE),null_sd=math.sqrt(var)/(n*SCALE))
def summarize(groups,mode):
    take=[g for g in groups if mode in g]
    mats=[np.asarray(g[mode]['matrix'])for g in take]
    n=sum(map(len,mats));diagonal=sum(m.trace()for m in mats)/n
    other=sum((m.sum()-m.trace())/(len(m)-1)for m in mats)/n
    # For each target its best training key amongst equally long alternatives.
    correct=sum((np.rint(np.diag(m)*SCALE)==np.rint(m.min(axis=0)*SCALE)).sum() for m in mats)
    ties=sum(((np.rint(m*SCALE)==np.rint(m.min(axis=0)*SCALE)).sum(axis=0)>1).sum()for m in mats)
    details=[]
    for g,m in zip(take,mats):
        q=len(m);d=float(m.trace())/q;alt=(float(m.sum())/q-d)/(q-1)
        details.append(dict(quire=g['design']['quire'],label=g['design']['hand_topic_currier'],n=q,
              correct=d,alternative=alt,gain=alt-d))
    out=dict(pairs=n,groups=len(take),windows=sum(g[mode]['n']*len(g['design']['right'])for g in take),
          matched=float(diagonal),off_diagonal=float(other),gain=float(other-diagonal),best_including_ties=int(correct),
          tied_minimum=int(ties),chance_best_without_ties=len(take),stability=mean(x for g in take for x in g[mode]['key_stability']),
          permutation=perm(mats),strata=details)
    if 'accuracy'in take[0][mode]:
        fits=[np.asarray(g[mode]['accuracy'])for g in take]
        out.update(true_letter_diagonal=float(sum(m.trace()for m in fits)/n),
            true_letter_off=float(sum((m.sum()-m.trace())/(len(m)-1)for m in fits)/n),
            truth_loss=mean(x for g in take for x in g[mode]['ordinary_loss']))
    return out
def qa():
    rng=np.random.default_rng(1234)
    for rounds in range(24):
        sizes=rng.integers(2,5,size=3)
        m=[rng.integers(0,10,size=(k,k))/4 for k in sizes];obs=sum(v.trace()for v in m)
        ranks=[0.]
        for a in m:
            values=[a[np.arange(len(a)),p].sum()for p in itertools.permutations(range(len(a)))]
            ranks=[f+t for f in ranks for t in values]
        u=perm(m)
        assert u['assignments']==len(ranks) and u['strictly_better']==sum(z<obs for z in ranks)
        assert u['equal']==sum(z==obs for z in ranks)
def run():
    out={}
    for setting in ['inner','outer','unused']:
        data=json.loads((D/(setting+'.json')).read_text());out[setting]={}
        assert set(data)=={'manuscript','sheets','severed','shared','scrambled'}
        for tag,z in data.items():
            opts={t:summarize(z['groups'],t)for t in ['whole','novel','boundary']}
            for topic,f in [('herbal',lambda q:q<8),('bath_stars',lambda q:q>=13)]:
                gs=[g for g in z['groups']if f(g['design']['quire'])]
                if gs:opts[topic]=summarize(gs,'whole')
            out[setting][tag]=opts
            u=opts['whole']
            print(setting,tag,'n',u['pairs'],'win',u['windows'],'matched,off,gain,p,stability',
               *[round(t,6)for t in [u['matched'],u['off_diagonal'],u['gain'],u['permutation']['p_better_or_equal'],u['stability']]],
                'best',u['best_including_ties'],'true',round(u.get('true_letter_diagonal',-1),5),
                'novel,edge',[(round(opts[t]['gain'],5),round(opts[t]['permutation']['p_better_or_equal'],5))for t in ['novel','boundary']])
    (D/'outcome.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':qa();run()

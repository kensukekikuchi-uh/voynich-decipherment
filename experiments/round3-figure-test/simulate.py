#!/usr/bin/env python3
"""Vectorized calibration under a planted onset distribution. Requires NumPy.
For each known mixture (weights in fourths), forecast-minus-optimal-null can
only be positive if it is positive against that fixed generating distribution.
Compute rigorous lower and upper bounds on frequency via EM and concavity."""
from check import HERE,read,dist,precheck
import numpy as np, json,itertools,string,sys
def make(n,p):
    alphabet=string.ascii_lowercase
    A=np.array([[p[k][t] for t in alphabet] for k in 'BNL'])
    R=np.array([p['R'][t] for t in alphabet]);rng=np.random.default_rng(944720+n)
    B=2500
    sources={'R':R}
    for q in itertools.product(range(5),repeat=3):
        if sum(q)==4:sources[''.join(map(str,q))]=np.array(q)@A/4.
    draws=np.concatenate([rng.multinomial(n,u,size=B) for u in sources.values()]).astype(float)/n
    w=np.full((len(draws),3),1./3)
    base=draws@np.log2(R); hi=np.full(len(draws),np.inf);lo=-hi.copy()
    # EM update. Supporting hyperplane gives a certified interval at every step.
    ids=np.arange(len(draws))
    for rep in range(601):
        if not len(ids):break
        q=w@A
        grad=(draws[ids]/q)@A.T
        if rep%10==0:
            upper=base[ids]-(draws[ids]*np.log2(q)).sum(axis=1)
            lower=upper-(grad.max(axis=1)-1)/np.log(2.)
            hi[ids]=np.minimum(hi[ids],upper)
            lo[ids]=np.maximum(lo[ids],lower)
            keep=(lo[ids]<=1e-10)&(hi[ids]>=-1e-10)
            w=w[keep];grad=grad[keep];ids=ids[keep]
        w*=grad
        w/=w.sum(axis=1,keepdims=True)
    assert (lo<=hi+1e-9).all()
    got={}
    for i,name in enumerate(sources):
        a=lo[i*B:(i+1)*B];b=hi[i*B:(i+1)*B]
        got[name]=[int(sum(a>1e-10)),int(sum(b>=-1e-10))]
    return {'draws':B,'n':n,'positive':got,
            'highest_grid_null':[max(v[j] for k,v in got.items() if k!='R') for j in range(2)]}
if __name__=='__main__':
    d=read('numbers.json');precheck(d);p=dist(d);r={}
    for k,t in sorted(d['test'].items()):
        if not t:continue
        r[k]=make(len(t),p)
        print(k,len(t),'R',r[k]['positive']['R'],'worst simulated grid null',r[k]['highest_grid_null'])
    if '--write' in sys.argv:(HERE/'simulation.json').write_text(json.dumps(r,sort_keys=True,indent=1)+'\n')
    assert r==read('simulation.json')


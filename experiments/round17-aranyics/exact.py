"""Conditional exact tests at fixed margins. A 'trial' is one code, not an inference of a word."""
import math
from collections import defaultdict
def pvec(N,positive,draws,odds):
    # Fisher's noncentral hypergeometric law; no between-unit independence asserted.
    lo=max(0,draws-(N-positive));hi=min(draws,positive)
    weights={i:math.comb(positive,i)*math.comb(N-positive,draws-i)*odds**i for i in range(lo,hi+1)}
    total=sum(weights.values())
    return {i:w/total for i,w in weights.items()}

def law(strata,odds=1):
    dist={0:1.}
    for (n,p,k,v) in strata:
        pmf=pvec(n,p,k,odds)
        nextd=defaultdict(float)
        for i,a in dist.items():
            for j,b in pmf.items():nextd[i+j]+=a*b
        dist=nextd
    assert abs(sum(dist.values())-1)<1e-9
    return dist

def test(strata,alpha=.025):
    ns=sum(t[0] for t in strata);pos=sum(t[1] for t in strata);draw=sum(t[2] for t in strata);obs=sum(t[3] for t in strata)
    for n,p,k,v in strata:assert 0<=v<=min(p,k)<=max(p,k)<=n and k-v<=n-p
    d=law(strata);d3=law(strata,3)
    tail=lambda x,z:sum(v for i,v in x.items() if i>=z)
    prob=tail(d,obs)
    threshold=min([i for i in d if tail(d,i)<=alpha],default=None)
    return dict(strata=len(strata),informative=sum(min(p,k)>max(0,k-n+p) for n,p,k,v in strata),
        total=ns,selected=draw,selected_hits=obs,other=ns-draw,other_hits=pos-obs,conditional_mean=sum(i*v for i,v in d.items()),
        upper_p=min(1.,prob),maximum=max(d),threshold=threshold,
        power_at_conditional_OR3=tail(d3,threshold) if threshold is not None else 0.,
        min_p_at_max=d[max(d)])
def signs(pairs):
    n=sum(i!=j for i,j in pairs);x=sum(i and not j for i,j in pairs)
    return dict(pairs=len(pairs),final_only=x,other_only=n-x,upper_p=sum(math.comb(n,i) for i in range(x,n+1))/2**n)
def plant(strata):
    # Artificial strongest signal preserving numbers of observations in each role.
    return test([(n,k,k,k) for n,_,k,_ in strata])
def checks():
    assert test([(5,1,1,1),(10,1,1,1)])['upper_p']==.2*.1
    assert abs(test([(5,2,2,2)])['upper_p']-.1)<1e-10
    assert signs([(1,1),(0,0),(1,0)])['upper_p']==.5
    assert pvec(4,1,1,3)=={0:.5,1:.5}
    assert test([])['upper_p']==1 and test([])['power_at_conditional_OR3']==0
if __name__=='__main__':checks()

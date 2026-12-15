"""Sensitivity to which observed heads receive a known match. No claims about the actual probability of an index."""
from analysis import *
from random import Random
from math import prod
def align_probability(A,B,targets,injected):
    # Under exact test there are no other hits, so observed=maximum.
    change=Counter();hit=Counter()
    for (k,g,f,n),(z,a,l,p,c,h) in zip(targets,injected):
        change[k,g,f,n]-=1
        j=(k,p,0,2 if 6<=l<=7 else 3 if l>=8 else 1 if l>=4 else 0)
        assert c==0
        hit[j]+=1;change[j]+=1
    return prod(comb(A[j]+change[j],m)/comb(A[j]+B[j]+change[j],m) for j,m in hit.items())
def estimates(t=4000):
    Z=read('intersections')['ZL'];seed=315729;rng=Random(seed)
    pos=[(k,p,f,l) for k,n,j,r,p,f,l,tags in Z['rows'] if r==0]
    assert len(pos)==276 and all(set(sets('ZL')['inside']).isdisjoint(tags[0]) for k,n,j,r,p,f,l,tags in Z['rows'] if r!=2)
    A=Counter(pos);B=Counter((k,p,f,l) for k,n,j,r,p,f,l,tags in Z['rows'] if r==1)
    C=labels['ZL']['inside'];control=read('controls')['injected'];summary={}
    for n in (1,5,8,13):
        if str(n) in control:
            assert round(align_probability(A,B,pos[:n],C[:n]),8)==control[str(n)]['strata']['p_right']
        ps=[align_probability(A,B,rng.sample(pos,n),rng.sample(C,n)) for _ in range(t)]
        a=sum(0<p<.05-1e-12 for p in ps)
        b=a if pair_test(n,0)<.05 else 0
        summary[n]=dict(n=n,strata_pass=a,both_pass=b,estimated_both=b/t,median_p=sorted(ps)[t//2])
    return dict(seed=seed,placements_per_n=t,summary=summary)
if __name__=='__main__':
    x=estimates()
    print(x)
    Path('placement.json').write_text(json.dumps(x,indent=2)+'\n')

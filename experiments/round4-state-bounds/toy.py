"""A separate exhaustive audit: no manuscript data and no project modules."""
import itertools as it,math,json
from collections import Counter
from pathlib import Path
def H(c):
    n=sum(c)
    return -math.fsum((i/n)*math.log2(i/n) for i in c if i)
def extract(c):
    # c is a weighted set of (start state, finite sign string).
    first=Counter();out=Counter();starting=Counter()
    for (s,x),v in c.items():
        first[x[0]]+=v;out[x]+=v;starting[s,x[0]]+=v
    a=H(out.values())-H(first.values())
    b=H(c.values())-H(starting.values())
    return a,b,a-b,starting
def sorted_upper(c,k):
    v=[sorted((c[s,i]for i in range(k)),reverse=True)for s in (0,1)]
    m=[a+b for a,b in zip(*v)]
    return H(c.values())-H(m)
def swap_counts():
    count=0
    for digits in it.product(range(3),repeat=6):
        if not sum(digits):continue
        c=Counter({(i//3,i%3):v for i,v in enumerate(digits)})
        x=sorted_upper(c,3);best=-1
        for a in it.permutations(range(3)):
            for b in it.permutations(range(3)):
                merged=[c[0,u]+c[1,v]for u,v in zip(a,b)]
                best=max(best,H(c.values())-H(merged));count+=1
        assert abs(best-x)<1e-11
    return count
def go():
    total=0;highest=-1;lowest=1
    for n in (2,3,4):
        for pattern in it.product(range(2),repeat=n-1):
            # Unequal arbitrary multiplicities, including zeros and correlation
            # between initial bit, first symbol, all later symbols, and layout.
            prior=Counter()
            for state in (0,1):
                for w in it.product(range(2),repeat=n):
                    amt=(2*state+7*w[0]+w[-1]+sum(pattern)+sum((i+1)*x for i,x in enumerate(w)))%5
                    prior[state,w]=amt
            base=extract(prior)
            for key in it.product(range(2),repeat=2):
                for change in it.product(range(2),repeat=8):
                    crypt=Counter()
                    for (s,w),cnt in prior.items():
                        t=s;enc=[]
                        for j,letter in enumerate(w):
                            g=key[t]^letter;enc.append(g)
                            if j<n-1:t=change[4*t+2*g+pattern[j]]
                        crypt[s,tuple(enc)]+=cnt
                    sec=extract(crypt)
                    assert abs(base[1]-sec[1])<1e-11
                    gap=base[0]-sec[0];highest=max(gap,highest);lowest=min(gap,lowest)
                    assert abs(gap-(base[2]-sec[2]))<1e-11
                    assert -1.0000001<gap<1.0000001
                    assert base[0]<=sec[1]+sorted_upper(sec[3],2)+1e-10
                    total+=1
    # Same state retained; key[t]=t toggles sign, perfect correlation.
    P=extract(Counter({(0,(0,0)):1,(1,(1,0)):1}))
    C=extract(Counter({(0,(0,0)):1,(1,(0,1)):1}))
    assert abs(C[0]-P[0]-1)<1e-12
    # Two independent fresh bits not retained in one state can explain a
    # transformation forbidden in the strict family (4 clear suffixes -> 1).
    PX=extract(Counter({(0,(0,a,b)):1 for a,b in it.product(range(2),repeat=2)}))
    CX=extract(Counter({(0,(0,0,0)):4}))
    assert PX[0]-CX[0]==2
    return dict(exhaustive_cases=total,min_gap=round(lowest,10),max_gap=round(highest,10),
         attained_absolute_bound=C[0]-P[0],outside_class=PX[0]-CX[0],checked_mergings=swap_counts())
if __name__=='__main__':
    x=go();print(x,flush=True)
    Path(__file__).with_name('toy.json').write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')

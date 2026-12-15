"""Simulate identifiable line breaks using the held-out interior reservoir.
Exact conditional decision by rook polynomials or a certified combinatorial upper bound.
"""
from score import *
from functools import lru_cache
@lru_cache(25000)
def cached(n,idx):
    m=np.zeros((n,n),dtype=bool)
    m.reshape(-1)[list(idx)]=True
    return tuple(dist(m))
def elem(degs):
    p=[1]
    for x in degs:
        v=int(x)
        if v:p=polyprod(p,[1,v])
    return p
def upper(segments,x):
    """Integer bound on tail: E binom(X,k) >= P(X>=x)*binom(x,k), k<=x.
    The number of k-edge matchings is at most the kth elementary symmetric
    coefficient of the row degrees, and separately of the column degrees.
    Summing X over independent strata multiplies the generating polynomials
    for these binomial moments. This shortcut only certifies unequivocal hits.
    """
    vals=[1]
    for n,idx in segments:
        if not idx:continue
        m=np.zeros((n,n),bool)
        m.reshape(-1)[list(idx)]=True
        e1=elem(m.sum(axis=0));e2=elem(m.sum(axis=1))
        v=[min(a,b)*math.factorial(n-k)for k,(a,b)in enumerate(zip(e1,e2))]
        vals=polyprod(vals,v)
    return any(120*int(vals[k])<int(vals[0])*math.comb(int(x),k) for k in range(1,min(x+1,len(vals))))
def reject(segments,x):
    if x<=1 and max((n for n,idx in segments),default=1)<=120:
        # For X>=1 a single available edge is already present with probability 1/n.
        return False
    if any(len(idx)>=20 for _,idx in segments)and upper(segments,x):return True
    g=[1]
    for n,idx in segments:
        if idx:g=polyprod(g,cached(n,idx))
    assert g[int(x)]>0
    return 120*sum(g[int(x):])<sum(g)
def stacked(z,phase,donor,refs,N,rng):
    """Rows match the observed break before any injection. 0 indexes no injection."""
    parts=[s.full for s in z]
    pools=[donor[phase,s.side,len(s.full)] for s in z]
    can=np.array(list(map(bool,pools)))
    support=0.
    for q in pools:
        if q:support+=sum(t in refs for t in q)/len(q)
    left={};right={}
    l=np.zeros((N,len(z)),dtype=np.int32)
    r=l.copy()
    for t,(s,p) in enumerate(zip(z,pools)):
        cut=len(s.left)
        strings=[s.full]+p
        a=np.array([left.setdefault(u[:cut],len(left))for u in strings])
        b=np.array([right.setdefault(u[cut:],len(right))for u in strings])
        v=rng.integers(1,len(strings),size=N)if p else np.zeros(N,dtype=int)
        l[:,t]=a[v];r[:,t]=b[v]
        assert a[0]==left[s.left] and b[0]==right[s.right]
    ok=np.zeros((len(left),len(right)),dtype=bool)
    for w in refs:
        for k in range(1,len(w)):
            if w[:k]in left and w[k:]in right:ok[left[w[:k]],right[w[k:]]]=True
    actual_l=np.array([left[s.left] for s in z]);actual_r=np.array([right[s.right]for s in z])
    return l,r,actual_l,actual_r,can,ok,support
def power(seams,phase,db,donor,seed,rep):
    rng=np.random.default_rng(seed)
    n=len(seams)
    draws=rng.permuted(np.broadcast_to(np.arange(n),(rep,n)),axis=1)
    data=[stacked(z,phase,donor,db[c[0]],rep,rng)for c,z in blocks(seams)]
    available=sum(int(z[4].sum())for z in data);support=sum(x[6]for x in data)
    trials=[]
    for frac in [.1,.25,.5,1.]:
        target=math.floor(n*frac+.5)
        flagged=draws<target
        used=np.zeros(rep,dtype=int);changed=used.copy();obs=used.copy()
        exp=np.zeros(rep)
        vec=[[]for _ in range(rep)];i=0
        for l,r,a,b,can,ok,_ in data:
            size=len(a)
            chosen=flagged[:,i:i+size]&can[None,:];i+=size
            used+=chosen.sum(1)
            A=np.where(chosen,l,a);B=np.where(chosen,r,b)
            changed+=((A!=a)|(B!=b)).sum(1)
            M=ok[A[:,:,None],B[:,None,:]]
            obs+=M.trace(axis1=1,axis2=2)
            exp+=M.sum(axis=(1,2))/size
            for j in np.where(M.any(axis=(1,2)))[0]:
                vec[j].append((size,tuple(int(u) for u in np.flatnonzero(M[j]))))
        assert i==n and used.max()<=target
        rejects=sum(reject(v,int(x)) for v,x in zip(vec,obs))
        # Strict 1/120 (0.05/6) threshold. No IT2a or image requirements.
        p=rejects/rep
        trials.append(dict(fraction=frac,target=target,mean_drawn=float(used.mean()),mean_changed=float(changed.mean()),
            mean_hits=float(obs.mean()),mean_conditional_null=float(exp.mean()),rejected=rejects,power=p,
            MC_SE=math.sqrt(p*(1-p)/rep),mean_effective_injected_fraction=float(used.mean())/n))
    return dict(n=n,can_replace=available,unavailable=n-available,seed=seed,repetitions=rep,
                expected_donor_hits_full_replacement=support,scenarios=trials)
if __name__=='__main__':
    out={}
    db,s,donor,_=vms(Path(sys.argv[1]),'ZL3b-n.txt')
    for i,phase in enumerate(['test','Q20']):
        out[phase]={}
        for j,how in enumerate(['m','am','none']):
            y=power([r for r in s[phase]if r.how==how],phase,db,donor,12011290+10*i+j,800)
            print(phase,how,y['can_replace'],y['n'],[a['rejected']for a in y['scenarios']],flush=True)
            out[phase][how]=y
    (Path(sys.argv[2])/'power.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')

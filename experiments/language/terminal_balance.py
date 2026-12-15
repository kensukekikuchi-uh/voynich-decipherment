"""Exploratory alternate test after predictive controls were weak. See README-ja.md.
Within the same panel and identical literal base, if the ONLY change at a line end
were r -> m, the *combined* rate of r or m should not change. Test the seven
individual suffixes and m union each one, plus r/m/iin as a post hoc diagnostic.
"""
from end_m import *
import itertools
def table(t,mode):
    meta,loc,para,labels=corpus(t);d=defaultdict(lambda: np.zeros((2,len(SUF)),int))
    for (pg,i),(r,ws,raw) in loc.items():
        if not r.startswith('P'):continue
        a=re.fullmatch(r'f(\d+)[rv].*',pg)
        if not a:continue
        leaf=int(a[1])
        b=re.sub(r'<[^>]*>','',raw.replace('<->','.')).replace('{','').replace('}','').replace("'",'')
        words=b.split('.')
        for j,w in enumerate(words):
            m=re.fullmatch('([a-z]*[ao])(m|r|l|s|n|in|iin)',w)
            if not m:continue
            base,tail=m.groups()
            if mode=='prev_y' and (j==0 or not re.fullmatch('[a-z]+',words[j-1])):continue
            prev='y' if j and words[j-1].endswith('y') else 'not_y'
            if mode=='prev_y':grp=(leaf,pg,base,prev)
            elif mode=='not_initial':
                if not j:continue
                grp=(leaf,pg,base)
            elif mode=='a':
                if base[-1]!='a':continue
                grp=(leaf,pg,base)
            elif mode=='o':
                if base[-1]!='o':continue
                grp=(leaf,pg,base)
            elif mode=='leaf':grp=(leaf,base)
            else:grp=(leaf,pg,base)
            d[grp][int(j==len(words)-1),SUF.index(tail)]+=1
    d={k:v for k,v in d.items() if (v.sum(1)>0).all()}
    return np.asarray(list(d.values())),list(d.keys())
def evaluate(t,mode,seed=408018,N=9999):
    a,keys=table(t,mode)
    m=a[:,0,:];e=a[:,1,:];T=e.sum();A=m.sum(1);B=e.sum(1);P=a.sum(1);n=P.sum(1)
    # each terminal token assigned equal weight; average matched internal rates.
    delta=e-m*(B/A)[:,None];target=e.sum(0)/T;expect=(m*(B/A)[:,None]).sum(0)/T
    lab=SUF+['m+'+s for s in SUF[1:]]+['m+r+iin']
    v=np.asarray([[int(s in x.split('+')) for s in SUF] for x in lab],float).T
    d=delta@v
    # leaf-cluster bootstrap, all words on a leaf held together.
    leaf=np.asarray([k[0] for k in keys]);leaves,ids=np.unique(leaf,return_inverse=True);k=len(leaves)
    u=np.zeros((k,len(lab)));np.add.at(u,ids,d)
    counts=np.bincount(ids,weights=B)
    rng=np.random.default_rng(seed)
    rr=rng.multinomial(k,np.ones(k)/k,size=N)
    boots=(rr@u)/(rr@counts)[:,None]
    # Conditional exchangeability reference described in README; no independent-word p values.
    rand=np.zeros((N,len(SUF)))
    for i in range(len(a)):
        if np.count_nonzero(P[i])<2:continue
        chosen=rng.multivariate_hypergeometric(P[i],B[i],size=N,method='marginals')
        rand+=chosen-(P[i]-chosen)*(B[i]/A[i])
    sims=(rand@v)/T
    sd=sims.std(0);sd[sd<1.e-12]=1
    zmax=np.abs(sims/sd).max(1)
    dbar=d.sum(0)/T
    alltests={}
    for j,h in enumerate(lab):
        p=(1+np.count_nonzero(zmax>=abs(dbar[j]/sd[j])-1.e-10))/(N+1)
        alltests[h]={'rate_line_end':float(target@v[:,j]),'rate_matched_interior':float(expect@v[:,j]),
              'delta_pp':round(100*float(dbar[j]),5),'leaf_95_pp':[round(float(x)*100,5) for x in np.quantile(boots[:,j],[.025,.975])],
              'maxT_2s_14':round(float(p),6)}
    z={'strata':len(a),'leaves':k,'n_line_ends':int(T),'n_interior':int(A.sum()),'tests':alltests}
    # Simulate a pure replacement against re-randomized positions. Re-use the same
    # latent stem counts as null so all possible positions are exchangeable by construction.
    if mode=='panel' and t=='ZL3b-n':
        simsN=1000
        ctl={}
        # Draw terminal counts exactly once; all candidates see identical synthetic lines.
        latent=np.zeros((simsN,len(SUF)))
        inside=np.zeros_like(latent)
        for i in range(len(a)):
            chosen=rng.multivariate_hypergeometric(P[i],B[i],size=simsN,method='marginals')
            latent+=chosen;inside+=(P[i]-chosen)*(B[i]/A[i])
        latent/=T;inside/=T
        for suffix in ('r','l','iin'):
            j=SUF.index(suffix)
            sim=latent.copy()
            sim[:,0]+=sim[:,j];sim[:,j]=0.
            diff=sim-inside
            joint=np.abs(diff[:,[0]]+diff[:,1:])
            ctl[suffix]={'fraction_smallest_abs_delta_recovers_alias':float((np.argmin(joint,axis=1)==j-1).mean()),
                         'median_abs_pp_combined':float(np.median(joint[:,j-1])*100),
                         'control_repeats':simsN}
        z['synthetic']=ctl
    return z
def main():
    out={}
    for t in DIGEST:
        out[t]={}
        for mode in (['panel','leaf','not_initial','prev_y','a','o'] if t=='ZL3b-n' else ['panel','prev_y']):
            z=evaluate(t,mode)
            out[t][mode]=z
            print(t,mode,z['n_line_ends'],z['n_interior'],{x:(v['delta_pp'],v['maxT_2s_14']) for x,v in z['tests'].items() if x in ('m','r','l','iin','m+r','m+iin','m+r+iin')})
            if 'synthetic' in z:print(z['synthetic'])
    json.dump(out,open(ROOT/'terminal_balance.json','w'),indent=2)
if __name__=='__main__':main()

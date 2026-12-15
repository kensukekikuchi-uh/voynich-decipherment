"""Frequency-preserving held-out shuffles. Original source keys are never refitted.
Use the 30 jointly eligible sheets. Preserve exact selection offsets; two separate nulls:
1 within each target run scramble the visible code units (fixed multiset);
2 permute whole target words of equal code length within the panel (fixed types, slots & breaks).
"""
from across import *
R=999
def transforms(words,method,panel):
    rr=np.random.default_rng(salt('heldout-m1:'+method+panel))
    size=sum(sum(map(len,row))for row in words)
    base=np.arange(size,dtype=np.int32)
    ix=np.tile(base,(R+1,1))
    k=0;locations=defaultdict(list)
    for runid,row in enumerate(words):
        last=k
        for w in row:
            locations[len(w)].append(k)
            k+=len(w)
        if method=='run':
            p=np.argsort(rr.random((R,k-last)),axis=1)
            ix[1:,last:k]=p+last
    if method=='words':
        for n,starts in sorted(locations.items()):
            pos=np.asarray(starts)
            p=np.argsort(rr.random((R,len(pos))),axis=1)
            for u in range(n):ix[1:,pos+u]=pos[p]+u
    assert np.all(ix[0]==base) and np.all(np.sort(ix,axis=1)==base)
    return ix
def tables(side,left):
    table=[]
    for p in left:
        code=side['records']['keys'][p]['best']
        q=np.array([ALPH.index(x)for x in code])
        table.append(EXTERNAL[np.ix_(q,q,q,q)].ravel())
    # gain = loss(alternatives) - loss(true) = logP(true)-mean logP(alternative)
    n=len(table);t=np.stack(table,axis=0)
    return (n*t-t.sum(axis=0,keepdims=True))/(n-1)
def calc(ixtext,points,delta):
    offset=np.asarray(points)
    q=ixtext[:,offset]
    for k in (1,2,3):q=q*23+ixtext[:,offset+k]
    score=delta[q].mean(axis=1)
    different=(q[1:]!=q[0]).mean()
    return score,float(different)
def stats(v,frac):
    z=v[1:];d=float(v[0]);m=float(z.mean());g=d-m
    return dict(observed=d,shuffled_mean=m,excess=g,random95=np.percentile(z,[2.5,97.5]).tolist(),
        p=(1+int((z>=d-1e-12).sum()))/(R+1),fraction_changed=float(np.mean(frac)),
        replicates=R,replicate_digest=hashlib.sha256(np.round(z,10).astype('<f8').tobytes()).hexdigest())
def main():
    ctx=score_both();base=json.loads((D/'across.json').read_text());out={}
    for case in ['manuscript','sheets','shared']:
        out[case]={}
        for method in ['run','words']:
            totals=defaultdict(list);moved=defaultdict(list)
            for mode,other in [('inner','outer'),('outer','inner')]:
                pages,_,_=plan(mode)
                on=ctx[mode][case];off=ctx[other][case]
                for idx in sorted(set(on)&set(off)):
                    a=on[idx];b=off[idx]
                    conj=[p for p in a['design']['left']if p[:-1]in [v[:-1]for v in b['design']['left']]]
                    if len(conj)<2:continue
                    complement=[p[:-1]+('r'if mode=='inner'else'v')for p in conj]
                    loss={'same':tables(a,conj),'across':tables(b,complement)}
                    for i,src in enumerate(conj):
                        p=a['design']['right'][a['design']['left'].index(src)]
                        raw=a['obs'][p];offsets=np.cumsum([0]+list(map(len,raw)))
                        ix=transforms(pages[p],method,p)
                        data=np.asarray([ALPH.index(c)for c in ''.join(raw)],dtype=np.int32)[ix]
                        for signal,kind in [('whole','score'),('boundary','edge')]:
                            starts=[offsets[r]+s for r,s in a[kind][p]]
                            for way,delta in loss.items():
                                u,frac=calc(data,starts,delta[i]);totals[signal,way].append(u)
                                moved[signal,way].append(frac)
            output={}
            for (signal,way),records in totals.items():
                agg=np.mean(records,axis=0);ref=base[case][signal]['summary']['raw'][way]
                assert len(records)==2*ref['pairs']==60 and abs(agg[0]-ref['gain'])<1e-10
                s=stats(agg,moved[signal,way]);output.setdefault(signal,{})[way]=s
                print(case,method,signal,way,*[round(s[k],5)for k in ('observed','shuffled_mean','excess','p','fraction_changed')],flush=True)
            out[case][method]=output
    write(D/'heldout_shuffle.json',out)
if __name__=='__main__':main()

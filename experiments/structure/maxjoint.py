#!/usr/bin/env python3
"""Can the 100 boundary transforms collectively recover a planted key?
Five-fold blocked cross-scoring. A common permutation of positions is used for
all 100 transforms in each iteration; compares max standardized score per draw.
Exploratory calibration, not an untouched test on a new manuscript."""
from inverse import *
def scrambled(lat):
    rng=random.Random(197154)
    words=[w for l in lat for w in l.words if w];rng.shuffle(words)
    return [replace(l,words=tuple(words.pop() if w else '' for w in l.words)) for l in lat]
def joint(rows,B=1999):
    normal=prepare(rows['within']);wrap=prepare(rows['line'])
    ar,x,y=wrap
    candidates=list(itertools.product(normal[1],normal[2]));K0=len(candidates)
    tables=np.empty((5,K0,K,K));left=[];right=[]
    for j,(a,b) in enumerate(candidates):
        train=normal[0].copy();train['x']=normal[1][a];train['y']=normal[2][b]
        for fold in range(5):
            tables[fold,j]=table(train[train['f']%5!=fold],alpha=50)
        left.append(x[a]);right.append(y[b])
    left=np.stack(left).T;right=np.stack(right).T
    rng=np.random.default_rng(771199)
    pg=co.defaultdict(list)
    for i,l in enumerate(ar):pg[l['f'],l['p'],l['h']].append(i)
    blocks=[];matches=[];var=np.zeros(K0);s=0;discard=0
    fs=np.zeros((5,K0));fn=np.zeros(5)
    for (f,p,h),inds in pg.items():
        n=len(inds);fold=f%5
        if n<=1:discard+=1;continue
        a=tables[fold,np.arange(K0),left[inds,None,:],right[None,inds,:]]
        assert a.shape==(n,n,K0)
        # Exact null-centered scores, retaining both row and column marginals.
        a=a-a.mean(0,keepdims=True)-a.mean(1,keepdims=True)+a.mean((0,1),keepdims=True)
        var+=(a*a).sum((0,1))/(n-1)
        fs[fold]+=a[np.arange(n),np.arange(n)].sum(0);fn[fold]+=n
        v=np.tile(np.arange(n,dtype=np.int32),(B+1,1));v[1:]=rng.permuted(v[1:],axis=1)
        v+=s+n*np.arange(n,dtype=np.int32);matches.append(v)
        blocks.append(a.reshape(-1,K0));s+=n*n
    A=np.concatenate(blocks);M=np.concatenate(matches,axis=1);del matches,blocks
    S=np.empty((B+1,K0));n=M.shape[1]
    for i in range(0,B+1,10):
        S[i:i+10]=A[M[i:i+10]].sum(1)
    assert np.allclose(S[0],fs.sum(0))
    Z=S/np.maximum(np.sqrt(var),1e-12)
    zmax=Z[1:].max(1)
    def item(j):
        obs=Z[0,j]
        return dict(a=candidates[j][0],b=candidates[j][1],delta_bits=round(float(S[0,j]/n),6),
                    z=round(float(obs),4),p_plus=round(float(((Z[1:,j]>=obs-1e-9).sum()+1)/(B+1)),6),
                    p_max=round(float(((zmax>=obs-1e-9).sum()+1)/(B+1)),6),
                    folds=np.round(fs[:,j]/fn,5).tolist())
    order=Z[0].argsort()[::-1]
    inv=candidates.index(('minus1','minus1'));raw=candidates.index(('surface','surface'))
    return dict(n=n,discard_singleton=discard,perms=B,choices=K0,
                null_max_z_95=round(float(np.percentile(zmax,95)),4),
                inverse_rank=int(np.where(order==inv)[0][0]+1),inverse=item(inv),surface=item(raw),
                ranked=[item(j) for j in order])
def main():
    zl=align();lat=latin(zl);result={}
    for name,l in [('FramedLatin',toy(lat)),('FramedShuffled',toy(scrambled(lat))),('ZL',zl),('IT',align('IT')),('RF',align('RF')),('VT',align('VT')),('Latin',lat)]:
        a=joint(pairs(l));result[name]=a
        print(name,a['n'],a['null_max_z_95'],'top',a['ranked'][0],'drop_one',a['inverse_rank'],a['inverse'],flush=True)
        (HERE/'maxjoint.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()

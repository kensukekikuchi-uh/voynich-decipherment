"""Infer one reversible key per training panel, then apply it unchanged to all within-stratum targets.
Slots are letters of the fixed 23-element codebook in layout.py; they are not prescribed sound values.
"""
from prepare import *
from cipher import nt,lm,solve
from attack import control_text
from external import independent
from statistics import mean
import numpy as np,random,math
assert sha(D/'design.json')=='05baf91c78ab4822865703a4bdcf3725f1bcbae04b535e04111f6682fccb2f91'
DESIGN=json.loads((D/'design.json').read_text())
CATS=('manuscript','sheets','shared','severed','scrambled')
def perm(seed):
    t=list(ALPH);random.Random(salt('letter-seed:'+seed)).shuffle(t)
    return ''.join(t)
def tr(x,book):return x.translate(str.maketrans(ALPH,book))
def invert(code):return ''.join(ALPH[code.index(x)]for x in ALPH)
def fake(pages,strata,mode,cat,pool,start):
    # Give each selected face its own continuous section. No shared plaintext slots across faces.
    # A real glyph-run is a string; sampled windows may overlap only inside one physical face.
    text={};gold={};secrets={};meta={};k=start
    for z,*_ in strata:
        group=str((z['quire'],z['hand_topic_currier']))
        for a,b in zip(z['left'],z['right']):
            for pg in (a,b):
                if pg in text:raise AssertionError('reused face')
                runs=[''.join(r)for r in pages[pg]]
                if cat=='manuscript':text[pg]=runs
                elif cat=='scrambled':
                    rng=random.Random(salt('scramble:'+mode+pg))
                    text[pg]=[''.join(rng.sample(t,len(t)))for t in runs]
                    assert all(Counter(s)==Counter(t)for s,t in zip(runs,text[pg]))
                else:
                    if cat=='sheets' or (cat=='severed' and pg==a):cue='sheet:'+a[:-1]+'|'+b[:-1]
                    elif cat=='severed':cue='severed:'+b
                    elif cat=='shared':cue='shared:'+group
                    else:raise ValueError(cat)
                    key=perm(cue)
                    g=[];begin=k
                    for x in runs:
                        y=pool[k:k+len(x)];k+=len(x)
                        assert len(x)==len(y)
                        g.append(y)
                    text[pg]=[tr(t,key)for t in g]
                    gold[pg]=g;secrets[pg]=invert(key)
                    assert all(tr(t,secrets[pg])==plain for plain,t in zip(g,text[pg]))
                    meta[pg]={'offset':begin,'end':k,'hidden_key':secrets[pg]}
                assert list(map(len,text[pg]))==list(map(len,runs))
            if cat in ('sheets','shared'):assert secrets[a]==secrets[b]
            if cat=='severed':assert secrets[a]!=secrets[b]
        if cat=='sheets':assert len({secrets[a]for a in z['left']})==len(z['left'])
    return text,gold,secrets,meta
def fit(samples,m,restarts):
    # Fit to the source only. The same fixed initial solver seed is used for every panel.
    sols=sorted(solve(nt(None,samples),m,2718801,restarts),reverse=True)
    assert len(sols)==restarts and all(sorted(p)==sorted(ALPH)for _,p in sols)
    return dict(best=sols[0][1],score=sols[0][0],runs=[key for _,key in sols],
                source_count=len(samples),source_digest=digest(samples))
def encode_indices(grams):
    return np.asarray([[ALPH.index(a)for a in w]for w in grams],np.int32)
def grids(keys,obs,starts,lab,plain):
    left,right=lab['left'],lab['right'];q=len(left);n=len(starts[right[0]])
    assert all(len(starts[p])==n for p in right)
    k=np.asarray([[[ALPH.index(c)for c in v]for v in keys[p]['runs']]for p in left])
    windows={p:[obs[p][idx][j:j+4]for idx,j in starts[p]]for p in right}
    xt=np.array([encode_indices(windows[p])for p in right])
    assert xt.shape==(q,n,4)
    predicted=k[:,0,:][:,xt]
    assert predicted.shape==(q,q,n,4)
    costs=-EXTERNAL[tuple(np.moveaxis(predicted,-1,0))]
    out=dict(n=n,matrix=costs.mean(axis=2).tolist(),target_digest=digest(windows))
    permuted=np.empty_like(xt)
    for i,p in enumerate(right):
        v=k[i][:,xt[i,:,-1]]
        out.setdefault('key_stability',[]).append(mean(float((x==y).mean())for x,y in itertools.combinations(v,2)))
        # Reversibility at every selected target window, not a check of semantics.
        assert np.array_equal(np.argsort(k[i,0])[predicted[i,i]],xt[i])
    if plain:
        actual=np.array([encode_indices([plain[p][idx][j:j+4] for idx,j in starts[p]])for p in right])
        out['accuracy']=(predicted[:,:,:,-1]==actual[None,:,:,-1]).mean(axis=2).tolist()
        out['ordinary_loss']=(-EXTERNAL[tuple(np.moveaxis(actual,-1,0))]).mean(axis=1).tolist()
    return out
def run(mode,cat,offset):
    pages,strata,brief=plan(mode)
    assert json.loads(json.dumps(brief))==DESIGN[mode]
    obs,gold,secrets,meta=fake(pages,strata,mode,cat,control_text('la'),offset)
    groups=[]
    for z,train,score,edge,novel in strata:
        keys={}
        for p,t in train.items():
            samples=[obs[p][a][b:b+3]for a,b in t]
            keys[p]=fit(samples,TRAIN,12)
        group=dict(design=z,keys=keys,whole=grids(keys,obs,score,z,gold))
        if z['edge']>0:group['boundary']=grids(keys,obs,edge,z,gold)
        if z['novel']>=12:group['novel']=grids(keys,obs,novel,z,gold)
        groups.append(group)
    return dict(mode=mode,case=cat,groups=groups,synthetic=meta)
TRAIN=lm('la');EXTERNAL=independent('la')[3]
if __name__=='__main__':
    mode=sys.argv[1];offset={'inner':220000,'outer':270000,'unused':320000}[mode]
    v={}
    for cat in CATS:
        v[cat]=run(mode,cat,offset)
        print(mode,cat,max((u['end']for u in v[cat]['synthetic'].values()),default=0),flush=True)
        write(D/(mode+'.json'),v)


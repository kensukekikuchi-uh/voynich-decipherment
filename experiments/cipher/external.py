"""External, equal-size language checks, no changes to fitted key or held-out folds."""
from conditional import *
ids={'la':0,'it':26961,'fr':17489,'de':2229,'en':1342,'es':2000}
def corpus(which):
    i=ids[which]
    x=Path('pg%d.txt'%i if i else 'ittb.txt').read_text()
    t=norm(x.split('*** START',1)[1].split('*** END',1)[0] if i else '\n'.join(s[9:] for s in x.splitlines() if s.startswith('# text = ')))
    assert len(t)>=135000
    return t[25000:135000]
def independent(which):
    t=corpus(which)
    xx=np.fromiter((ALPH.index(c) for c in t),np.int64)
    out=[];p=1./A
    for k in range(1,5):
        idx=np.zeros(len(xx)-k+1,dtype=np.int64)
        for j in range(k):idx=idx*A+xx[j:j+len(idx)]
        x=np.bincount(idx,minlength=A**k).reshape((A,)*k)
        p=(x+(10 if k>1 else .2)*p)
        p=p/p.sum(axis=-1,keepdims=True)
        out.append(np.log2(p))
    return out
def evaluate(rows,lexicon,models,reps=499):
    # Equal-width, within-page, EVA-endpoint-conditioned. Identical slot shuffles for all language models.
    labels=[]; chars=[]; positions=[]; fours=[];widths=[]
    for pg,idx,t,ws in rows:
        context=[]
        for w in ws:
            if w not in lexicon:context=[];continue
            s=lexicon[w];i=len(labels)
            labels.append((pg,w));widths.append(len(s))
            for j,c in enumerate(s):
                chars.append(ALPH.index(c));positions.append(2*i+j)
                context.append(len(chars)-1)
                if len(context)>=4:fours.append(context[-4:])
    positions=np.asarray(positions); tri=np.asarray(fours).T;col=np.zeros(2*len(labels),dtype=np.int32)
    col[positions]=np.asarray(chars)
    c4=positions[tri]; indices=c4//2;ofs=c4%2;n=len(labels)
    assert c4.shape[0]==4
    def score(idx):
        a,b,c,d=col[2*idx[indices]+ofs]
        return np.asarray([[-model[2][b,c,d].mean(),-model[3][a,b,c,d].mean()]for model in models.values()])
    orig=score(np.arange(n));groups=C.defaultdict(list)
    rng=np.random.default_rng(8703)
    for i,(pg,w) in enumerate(labels):groups[pg,widths[i],w[0],w[-1]].append(i)
    concat=np.array(list(itertools.chain.from_iterable(groups.values())))
    base=np.repeat(np.arange(len(groups)),[len(v) for v in groups.values()]);inv=np.argsort(concat)
    cost=[]
    for _ in range(reps):
        ix=concat[np.argsort(base+rng.random(n))[inv]]
        cost.append(score(ix))
    avg=np.mean(cost,axis=0)
    p=(1+(np.array(cost)<=orig).sum(axis=0))/(reps+1)
    return dict(test_4gram_count=len(fours),conditional_repeats=reps,by_model={
        l:dict(bits3=float(orig[i,0]),bits4=float(orig[i,1]),
            gain3=float(avg[i,0]-orig[i,0]),gain4=float(avg[i,1]-orig[i,1]),
            p3=float(p[i,0]),p4=float(p[i,1])) for i,l in enumerate(models)})
if __name__=='__main__':
    for entry in Path('FROZEN.sha256').read_text().splitlines():
        h,path=entry.split();assert sha(path)==h
    models={k:independent(k) for k in ids};E={};obs=list(read())
    for lang in ('la','it'):
        enc,truth,_=encrypted(obs,lang,45619 if lang=='la' else 63292)
        for case,rows in [('positive',enc),('manuscript',obs)]:
            z=from_saved(rows,lang,case)
            E[lang+'_'+case]=evaluate(phase(rows,'test'),z,models)
            print(lang,case,E[lang+'_'+case],flush=True)
            write('external.json',E)


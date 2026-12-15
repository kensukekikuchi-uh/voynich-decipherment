"""Cross-sheet conditional coding tests of the single q-marker null."""
from codec import *
import numpy as np
from plant import frames,plant
def validate():
    assert __debug__
    for f,digest in [('codec.py','42d52902d287843e8391d1768f51b154cfc0ab1703aa31bdf47031e5911c794c'),
                     ('plant.py','3297b6d6289b3edbec9f99107aa4d653b224a2747c609ecea721a682ce9acd32'),
                     ('slots.json','aad020a26486deaa1c7dfef5129fad9825276a4afc2dbb1a4833a92dff5fd6c8')]:
        assert sha((D/f).read_bytes())==digest
def rn(a):return round(float(a),8)
def keys(r):return ((r.a,),(r.a,r.x),(r.a,r.x,r.base[2:3]or '#'))
def fit(rows):
    counts=defaultdict(lambda:[0,0])
    for r in rows:
        for u in ((),)+keys(r):
            counts[u][0]+=r.bit;counts[u][1]+=1
    def estimate(r):
        k,n=counts[()];p=(.5+k)/(1+n);out=[p]
        for v in keys(r):
            h,t=counts.get(v,(0,0));p=(h+8*p)/(8+t);out.append(p)
        return out
    return estimate,{','.join(k):v for k,v in counts.items()}
def symmetric(logodds,m):
    # Coefficient of x^m in product_i[1+x odds_i], on a base-2 log scale.
    b=np.full(m+1,-np.inf);b[0]=0
    for k,x in enumerate(logodds):
        n=min(k+1,m)
        b[1:n+1]=np.logaddexp2(b[1:n+1],b[:n]+x)
    return b[m]
def examine(rows,p,step,mode,seed,N):
    yy=np.array([r.bit for r in rows],dtype=np.float64)
    raw=np.log2(np.where(yy[None,:]==1,p,1-p))
    w=np.log2(p[step]/(1-p[step]))
    g=defaultdict(list)
    for j,r in enumerate(rows):
        key=(r.page,r.hand,r.j,r.a)
        if mode=='length':key+=(len(r.base),)
        if step==3:key+=(r.x,)
        g[key].append(j)
    test=np.zeros(N);rng=np.random.default_rng(seed)
    changing=informative=obs_var=obs_inf=0;uniform=model=expected=0.
    local=defaultdict(float)
    for key,q in g.items():
        marks=yy[q];m=int(marks.sum());n=len(q)
        group=rows[q[0]].sheet;local[group]+=0.
        if not m or m==n:continue
        changing+=1;obs_var+=n
        nw=math.log2(math.comb(n,m));uniform+=nw;weights=w[q]
        if max(weights)-min(weights)<1e-11:
            model+=nw;continue
        informative+=1;obs_inf+=n
        offset=nw-symmetric(weights,m)
        actual=float(marks@weights)+offset;local[group]+=actual
        model+=nw-actual;expected+=m*weights.mean()+offset
        # Given identical marker counts, choose m positions uniformly without replacement.
        choose=np.argpartition(rng.random((N,n)),m-1,axis=1)[:,:m]
        test+=weights[choose].sum(1)+offset
    score=uniform-model
    assert abs(score-sum(local.values()))<1e-7
    assert min(uniform,model)>=-1e-8 and expected<1e-7
    return dict(n=len(rows),ones=int(yy.sum()),all_cells=len(g),nonconstant_cells=changing,nonconstant_n=obs_var,
        informative_cells=informative,informative_n=obs_inf,raw_gain_bpt=rn(np.mean(raw[step]-raw[step-1])),
        raw_context_gain_bpt=rn(np.mean(raw[1]-raw[0])),raw_cost_per_marker=[rn(-q.mean())for q in raw],
        conditional_bits_uniform=rn(uniform),conditional_bits_model=rn(model),gain=rn(score),gain_per_eligible=rn(score/len(rows)),
        under_null_exact=rn(expected),under_null_mc=rn(test.mean()),null95=[rn(x)for x in np.percentile(test,[2.5,97.5])],
        p=(1+int(np.sum(test>=score-1e-8)))/(N+1),by_sheet={a:rn(b)for a,b in local.items()})
def run(rows,seed,N,second=False,length=False):
    tr=[z for z in rows if z.block=='O'];fun,counts=fit(tr)
    results={}
    for h,tag in enumerate('MT'):
        target=[z for z in rows if z.block==tag]
        assert not set(r.sheet for r in tr)&set(r.sheet for r in target)
        p=np.array([fun(r)for r in target]).T;step=3 if second else 2
        results[tag]=examine(target,p,step,'length'if length else 'exact',seed+23*h+61*step+int(length)*157,N)
    return results,counts
def passrule(q):return q['gain']>0 and q['p']<=.005
def compact(z):return [(s,q['n'],q['informative_n'],q['gain'],q['raw_gain_bpt'],q['p'])for s,q in z.items()]
def real():
    out={};allcounts={};use_second=False
    for h,tag in enumerate(SRC):
        z,ix=entries(read(tag));assert ix==json.loads((D/'slots.json').read_text())[tag]
        sub=out[tag]={}
        for name in ['first','length','second']:
            if name=='second'and not use_second:continue
            q,c=run(z,525607+h*30,3999,name=='second',name=='length')
            if tag=='ZL'and name=='first':use_second=all(passrule(q[k])for k in 'MT')
            sub[name]=q;allcounts[tag]=c;print(tag,name,compact(q),flush=True)
    dump(out,'observed.json');dump(allcounts,'training.json')
    return use_second
def demo(use_second):
    base=frames(read('ZL'));out={}
    for k,rule in enumerate(('context','first','second')if use_second else ('context','first')):
        records=[];main='second'if rule=='second'else 'first'
        for j in range(32):
            seed=799283+j
            obs,mask,checks=plant(base,seed,rule)
            if not records:print('Source mask',rule,checks,{g:t['eligible']for g,t in mask.items()},flush=True)
            else:assert mask==stored and checks==same
            stored=mask;same=checks
            resp={}
            for step in (['first','second']if use_second else ['first']):
                q,_=run(obs,seed+17093,999,step=='second')
                resp[step]=q
            records.append(resp)
        report={}
        for step in (['first','second']if use_second else ['first']):
            def both(r):return all(passrule(r[step][a])for a in 'MT')
            by={}
            for a in 'MT':
                rows=[r[step][a]for r in records]
                by[a]=dict(pass_count=sum(passrule(t)for t in rows),context_positive=sum(t['raw_context_gain_bpt']>0 for t in rows),
                   informative_median=rn(np.median([r['informative_n']for r in rows])),gain_median=rn(np.median([r['gain']for r in rows])))
            report[step]=dict(both=sum(both(r)for r in records),each=by)
        print(rule,report,flush=True)
        out[rule]=dict(roundtrip=checks,slots=stored,summary=report,trials=records)
    dump(out,'simulated.json')
if __name__=='__main__':
    validate();assert check()==4372
    choice=real();demo(choice)

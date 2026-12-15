"""Predeclared out-of-sheet test on physical wide blanks vs internal and ambiguous sites."""
from extract import *
import math,itertools
def fix():
    assert __debug__
    assert sha((D/'extract.py').read_bytes())=='8039d0af659023fb3ab0691a3433151ea2d3628a7a23e00f5ce3081cdf04b2fd'
    assert sha((D/'index.json').read_bytes())=='c4ec93822847d1c5595de2e92e4d74a207efc4ff8088c05d7791f4bd8217c9a7'
    rows=build()
    assert json.loads((D/'index.json').read_text())==index(rows)
    train=[q for q in rows if q['train']];test=[q for q in rows if not q['train']]
    assert {r['sheet']for r in test}.isdisjoint(r['sheet']for r in train)
    assert not set(PILOT)&set(r['page']for r in test)
    return train,test
def letters(data):
    return np.array([[ord(c)-97 for c in r['g']]for r in data],dtype=np.int32).T
def fit(data):
    x,y=letters(data)
    co=np.bincount(26*x+y,minlength=676).reshape(26,26)
    uni=(co.sum(0)+.5)/(len(y)+13)
    prob=(co+8*uni)/(co.sum(1,keepdims=True)+8)
    gain=np.log2(prob/uni)
    assert np.allclose(prob.sum(1),1.)
    return co, np.array([gain,np.log2(prob),np.broadcast_to(np.log2(uni),gain.shape)])
def rn(x):return round(float(x),8)
def interval(x):return [rn(a)for a in np.percentile(x,[2.5,97.5])]
def grouped(z,ids,kind):
    labels=np.array([r['sheet'] for r in z]);g,ix=np.unique(labels,return_inverse=True)
    n=len(g)
    ct=np.bincount(ix)
    boot=np.random.default_rng(550031+kind).integers(0,n,size=(9999,n))
    def stats(v):
        sums=np.bincount(ix,weights=v)
        d=sums/ct
        q=sums[boot].sum(1)/ct[boot].sum(1)
        return dict(average=rn(v.mean()),ci95=interval(q),sheet_equal_mean=rn(d.mean()),
            positive_sheets=int((d>1e-11).sum()),by_sheet={str(a):rn(b) for a,b in zip(g,d)})
    return stats,dict(zip(map(str,g),map(int,ct)))
def permute(data,name,sid):
    groups=defaultdict(list)
    for i,r in enumerate(data):
        key=(r['page'],r['no'])if name=='line'else(r['page'],r['band'],r['loc'])
        groups[key].append(i)
    rng=np.random.default_rng(3900741+sid+int(name=='line')*300)
    p=np.tile(np.arange(len(data),dtype='i2'),(4000,1))
    for group in groups.values():
        if len(group)<2:continue
        q=np.array(group)
        p[1:,q]=q[np.argsort(rng.random((3999,len(q))),axis=1)]
    assert np.all(np.sort(p,axis=1)==p[0])
    return list(groups.values()),p
def run(data,models,sid):
    x,y=letters(data)
    stats,counts=grouped(data,[],sid)
    info=dict(n=len(data),sheets=counts,pages=len(set(r['page']for r in data)),
       raw_gap_quartiles=[rn(v)for v in np.percentile([r['gap']for r in data],[25,50,75])],
       trained={},conditional={})
    for name,cost in models.items():
        one=cost[:,x,y]
        info['trained'][name]=dict(lift=stats(one[0]),mean_log2_probability=rn(one[1].mean()),mean_log2_baseline=rn(one[2].mean()))
    info['space_vs_inside_actual_log2_likelihood_ratio']=stats(models['space'][1,x,y]-models['inside'][1,x,y])
    for mode in ('position','line'):
        groups,p=permute(data,mode,sid)
        q=y[p]
        record=dict(groups=len(groups),changed_rate=rn(np.mean(q[1:]!=y)),
              hash=sha(p.astype('<i2').tobytes()),results={})
        for name,c in models.items():
            cost=c[0];target=cost[x,y];null=np.empty(len(data))
            for g in groups:
                # Exact conditional expectation from the observed marginal of this stratum.
                null[g]=cost[np.ix_(x[g],y[g])].mean(1)
            v=target-null
            test=cost[x[None,:],q].mean(1)
            assert abs(test[0]-target.mean())<1e-10
            record['results'][name]=dict(excess=stats(v),analytic_null=rn(null.mean()),mean_mc=rn(test[1:].mean()),mc95=interval(test[1:]),
                    upper=(1+int((test[1:]>=test[0]-1e-10).sum()))/4000,
                    lower=(1+int((test[1:]<=test[0]+1e-10).sum()))/4000)
        info['conditional'][mode]=record
    return info
def groups(test):
    for cls in ('wide','comma','inside','other_space'):
        yield cls,[r for r in test if r['kind']==cls]
    wide=[r for r in test if r['kind']=='wide']
    for label in ('strong','interior','exact','whole'):
        yield label,[r for r in wide if r[label]]
    yield 'without_y_or_q',[r for r in wide if r['g'][0]!='y' and r['g'][1]!='q']
def main():
    train,test=fix();m={};fitcounts={}
    for g in ('space','inside'):
        data=[q for q in train if q['kind']==g]
        a,b=fit(data);m[g]=b
        fitcounts[g]={chr(i+97)+chr(j+97):int(a[i,j]) for i,j in zip(*np.nonzero(a))}
    dump(fitcounts,'tables.json')
    out={}
    for j,(g,z) in enumerate(groups(test)):
        v=run(z,m,j);out[g]=v
        print(g,len(z),v['conditional']['position']['changed_rate'])
        for name in m:
            a=v['trained'][name]['lift'];t=v['conditional']['position']['results'][name];b=t['excess']
            print(name,round(a['average'],4),a['ci95'],round(b['average'],4),b['ci95'],b['positive_sheets'],t['upper'],v['conditional']['line']['results'][name]['upper'])
    dump(out,'scores.json')
if __name__=='__main__':main()

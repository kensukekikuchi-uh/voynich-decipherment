"""No key fitting: every injective letter assignment to the same leaf set has identical
line-conditioned bigram entropy. Reference windows are descriptive checks, not independent witnesses."""
from image_units import *
from attack import control_text,encrypt
from tri import encrypt3
from external import corpus,ids
from statistics import mean
def report(flat,lengths):
    # x is an arbitrary renaming. Never include a pair crossing a line boundary.
    assert len(flat)==sum(lengths)
    x=np.asarray(flat,dtype=np.int32)
    keep=np.ones(len(x)-1,dtype=bool);keep[np.cumsum(lengths)[:-1]-1]=False
    pairs=np.bincount((x[:-1]*23+x[1:])[keep],minlength=23*23).reshape(23,23)
    total=int(pairs.sum());assert total==len(x)-len(lengths)
    def h(count):
        prob=count[count>0]/total
        return float(-np.sum(prob*np.log2(prob)))
    return dict(units=len(flat),pairs=total,
                conditional=h(pairs)-h(pairs.sum(axis=1)),next_entropy=h(pairs.sum(axis=0)),
                best_successor=float(pairs.max(axis=1).sum()/total))
def stats(lines):
    leaves=sorted(set(itertools.chain.from_iterable(lines)))
    idx={w:i for i,w in enumerate(leaves)}
    assert len(idx)<=23
    return report([idx[x]for row in lines for x in row],[len(row)for row in lines])
from functools import lru_cache
@lru_cache(None)
def windows(l):
    txt=control_text(l[-2:])[:110000] if l.startswith('source_') else corpus(l)
    assert len(txt)==110000
    return np.fromiter((ALPH.index(c)for c in txt),np.int32)
@lru_cache(None)
def reference(lengths):
    n=sum(lengths);results={}
    for l in ['source_la','source_it']+list(ids):
        z=windows(l)
        v=[report(z[k:k+n],lengths)['conditional']for k in range(0,len(z)-n+1,n)]
        results[l]=dict(windows=len(v),min=min(v),mean=mean(v),max=max(v))
    return results
def compare(rows,proof):
    out=[]
    r=select(rows,'test')
    for z in proof['solutions']:
        branches=set(z['internal'])
        words=[decode(row.raw,branches)for row in r]
        assert all(set(y)<=set(z['leaf'])for y in words)
        h=stats(words);lens=tuple(map(len,words));base=reference(lens)
        h.update(lengths=list(lens),internal=z['internal'],references=base,
                 lowest_control=min(v['min']for v in base.values()),highest_control=max(v['max']for v in base.values()))
        out.append(h)
    return dict(lines=len(r),possible=len(out),min=min(t['conditional']for t in out),max=max(t['conditional']for t in out),
             controls_min=min(t['lowest_control']for t in out),controls_max=max(t['highest_control']for t in out),
             details=out)
def power(rows):
    q={}
    for l in ('la','it'):
        for shape in [1,2,3]:
            rr,_=encrypt(rows,l,shape)if shape!=3 else encrypt3(rows,l)
            r=select(rr,'test')
            code=stats([[k for k,c in row.gold] for row in r]);plain=stats([[c for k,c in row.gold]for row in r])
            assert abs(code['conditional']-plain['conditional'])<1e-12
            q[l+'_'+str(shape)]=dict(plain=plain,code=code)
    return q
if __name__=='__main__':
    rows=take();result={'positive':power(rows)}
    for label,data in [('literal',rows),('variant',alternate(rows)),('robust',robust(rows))]:
        for mode,rr in [('raw',data)]+list(modes(data).items()):
            name=('tree_'if mode=='raw'else 'atoms_'+mode+'_')+label
            d=compare(rr,json.loads((HOME/(name+'.json')).read_text()))
            print(name,*(d[k]for k in ['lines','possible','min','max','controls_min','controls_max']),flush=True)
            result[name]=d
    write(HOME/'entropy.json',result)


"""Post hoc calibration: disclose only the number of null types, not their identities.
Choose exactly three types by training CEILING, then freeze for both unseen sections.
This sensitivity cannot validate the manuscript has three nulls.
"""
from fixed import *
import numpy as np
def exact_three(rows):
    abc=sorted(set(itertools.chain.from_iterable(rows)));k=len(abc)
    assert k>=4
    ix={a:i for i,a in enumerate(abc)}
    x=np.array([v for r in rows for v in [ix[a] for a in r]+[k]],dtype=np.int16)
    bit=(1<<x.astype(np.int32))
    # Retain end-of-line sentinels so no pair across rows ever contributes.
    best=None
    for three in itertools.combinations(range(k),3):
        mask=sum(1<<a for a in three);y=x[(bit&mask)==0];q=(k+1)
        c=np.bincount(y[:-1]*q+y[1:],minlength=q*q).reshape(q,q)[:-1,:-1];n=c.sum()
        if n<1:continue
        def f(vec):
            tab=vec[vec>0];return (tab*np.log2(tab)).sum()
        h=float((f(c.sum(axis=1))-f(c))/n)
        value=(round(h,11),len(y),-mask)
        if best is None or value>best[0]:best=(value,[abc[i]for i in three])
    v,r=best
    assert abs(v[0]-plain_metric(rows,set(r))['H'])<1e-10
    return r
def evaluate_train(data):
    mask=exact_three(data['herbal'])
    return {phase:material(lines,mask)for phase,lines in data.items()}
def controls(lang):
    obj=json.loads((D/('control_'+lang+'.json')).read_text())
    # Reconstruct planted texts and within-line shuffles from reported seeds.
    inpt=control_text(lang)[140000:].replace('x','cs').replace('y','i').replace('z','s')
    a=list(ALPH);random.Random(obj['positive']['seed']).shuffle(a);table=dict(zip(ALPH,a))
    mark={c:k for k,seq in zip('xyz',['et','ip','ag'])for c in seq}
    stream={};p=0
    for phase,rr in split(take()).items():
        stream[phase]=[]
        for r in rr:
            while True:
                q=p;chars=[]
                while len(chars)<len(r.raw):
                    x=inpt[q];chars.append(table[x]);q+=1
                    if x in mark:chars.append(table[mark[x]])
                if len(chars)==len(r.raw):break
                p+=1
            p=q;stream[phase].append(chars)
    out={}
    for tag in ['positive','permuted']:
        if tag=='permuted':
            rng=random.Random(obj[tag]['shuffle_seed'])
            for rows in stream.values():
                for row in rows:rng.shuffle(row)
        for phase,rows in stream.items():
            assert abs(plain_metric(rows,set())['H']-obj[tag]['transfer'][phase]['none']['H'])<1e-10
        v=evaluate_train(stream)
        out[tag]={'exact':v['herbal']['mask']==obj[tag]['planted_nulls'],'transfer':v}
        print(lang,tag,v['herbal']['mask'],out[tag]['exact'],flush=True)
    return out
if __name__=='__main__':
    out={'controls':{lang:controls(lang)for lang in ['la','it']},'manuscript':{}}
    for name,info,data in observations():
        z=evaluate_train(data);out['manuscript'][name]=z
        print(name,z['herbal']['mask'],*(round(v['H'],5)for v in z.values()),flush=True)
    write(D/'three.json',out)


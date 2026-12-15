from norm2 import *
import numpy as np
from fractions import Fraction
from itertools import permutations
from compare38 import article
def images():
    x=json.loads(Path('locations.json').read_text())
    assert x['sha']=='94ceeb71635adc7bdf19b6f95b7057f9b792c5dc1430629e0cef640ec62cf7e4'
    readers=json.loads(Path('votes.json').read_text())
    gold=[p[-1] for p in x['cells']];ctrl=[i for i,l in enumerate(gold)if l!='?']
    assert len(ctrl)==16
    votes={k:p['votes']for k,p in readers.items()}
    assert all(len(w)==18 and set(w)<=set('ao?')for w in votes.values())
    hits={k:sum(w[i]==gold[i]for i in ctrl)for k,w in votes.items()}
    cal=sorted(k for k,n in hits.items()if n>=14)
    data={}
    for i,l in enumerate(gold):
        if l!='?':continue
        support={u:sum(votes[k][i]==u for k in cal)for u in 'ao'}
        data[x['cells'][i][0]]=dict(cell=i+1,qualifying=support,recognized=next((w for w,n in support.items()if n>=2),'?'))
    return dict(hits=hits,calibrated=cal,targets=data)
def masks():
    labels=tuple(S['explicit_invariant'])
    ranks={w:i for i,w in enumerate(labels)}
    t=parse('ZL','bbfjb')
    pf=raw('ZL')[1]
    # Include empty faces in training if present; abstain on zero-vector test.
    vec={k:[0]*len(labels)for k in pf}
    for k,words0 in t.items():
        page=k.split('.')[0]
        for w in words0:
            c=S['anchors'].get(w,'?')
            if c in ranks:vec[page][ranks[c]]+=1
    classes=sorted(set(pf.values()))
    def leaf(f):
        m=re.match(r'f(\d+)',f)
        return m[1]if m else f
    active=[k for k,x in vec.items()if any(x)]
    den=[];diff=[];obs=Counter()
    for f in active:
        dd=[];df=[]
        for cl in classes:
            tr=[vec[k]for k in pf if leaf(k)!=leaf(f) and pf[k]==cl]
            n=len(tr);assert n
            dd.append(n*n)
            df.append([n*v-sum(x)for v,x in zip(vec[f],zip(*tr))])
        den.append(dd);diff.append(df)
    diff=np.array(diff,dtype=np.int64)
    exact=np.sum(diff**2,axis=2)
    for i,f in enumerate(active):
        p=min((Fraction(int(a),b),co) for a,b,co in zip(exact[i],den[i],classes))[1]
        obs[pf[f],p]+=1
    target=Counter()
    for n,row,words0,gold in article()[6:]:
        assert t[row]==words0
        for w,key in zip(words0,gold):
            if w in S['anchors']:
                assert key==S['anchors'][w]
                target[key]+=1
    permhit=Counter();nperm=0
    for perm in permutations(range(len(labels))):
        dist=np.sum(diff[:,:,list(perm)]**2,axis=2)
        assert np.array_equal(exact,dist)
        nperm+=1
        hits=sum(n for w,n in target.items()if w not in ranks or perm[ranks[w]]==ranks[w])
        permhit[hits]+=1
    return dict(faces=len(pf),leaves=len({leaf(k)for k in pf}),counts=Counter(pf.values()),
               active=len(active),abstain=len(pf)-len(active),correct=sum(n for (a,b),n in obs.items()if a==b),
               confusion=sorted((a,b,n)for (a,b),n in obs.items()),perm=nperm,distance_equalities=nperm*int(exact.size),
               targets=target,retain_by_hit=sorted(permhit.items()),vectors_digest=hc(json.dumps(vec,sort_keys=True)))
def module():
    s=json.load(open('sums.json'))
    left=[nn-sum(x)for nn,x in zip(s['totals'],zip(*s['known'].values()))]
    return dict(totals=sum(s['totals']),subtotal={k:sum(v)for k,v in s['known'].items()},
                last_if_disjoint=left,last_if_disjoint_total=sum(left),printed_by_subtraction=6584-sum(map(sum,s['known'].values())))
if __name__=='__main__':
    print(json.dumps(dict(visual=images(),proxy=masks(),conditional=module()),indent=1))


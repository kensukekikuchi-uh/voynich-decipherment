"""Geometric power and sensitivity checks after the main test."""
from order import *
from math import prod
import random
def sortfill(g,rank):
    it=iter(sorted((a for a in flat(g) if a is not None),key=rank.get))
    return {k:[next(it) if a is not None else None for a in seq]for k,seq in g.items()}
def perf(p):
    q=[a for a in p if a]
    assert all(max(x)<=min(y) for x,y in zip(q,q[1:]))
    n=len(q)
    pure=Counter(a[0] for a in q if a[0]==a[-1])
    # Among nonempty packets, only pure ties may exchange without loss.
    return prod(factorial(i)for i in pure.values()),factorial(n)
def testperfect(a,b,size):
    ranks=train(a);u=v=1;inform=0
    for g in b.values():
        p=packet_data([ranks.get(k)for k in g],size)
        one=0
        for m in sliced(p):
            x,y=perf(m);u*=x;v*=y;one+=x<y
        inform+=bool(one)
    return u/v,inform
def power(g,t,cat,seed=81885,K=4000):
    rng=random.Random(seed);i=0
    n1=n2=n12=0;z=Counter()
    a,b,size=t[cat]
    allsym=sorted(set(flat(a)+flat(b))-{None})
    for i in range(K):
        x=allsym.copy();rng.shuffle(x);rank={k:j for j,k in enumerate(x)}
        if cat=='lines':
            ar=sortfill(g[cat],rank)
            aa={k:ar[k]for k in a};bb={k:ar[k]for k in b}
        else:aa=sortfill(a,rank);bb=sortfill(b,rank)
        p,f=testperfect(aa,bb,size)
        n1+=int(p<.05/3);n2+=int(f>=5);n12+=int(p<.05/3 and f>=5);z[f]+=1
    return dict(K=K,seed=seed,packet=n1,orientation=n2,both=n12,informative={str(k):n for k,n in sorted(z.items())})
def segments(seq,r):
    seq=[a for a in seq if a is not None]
    seen=set();n=0
    for x in seq:
        if not seen:n+=1
        elif x not in seen and len(seen)>=r:n+=1;seen.clear()
        seen.add(x)
    return n
def variants(g):
    n=sum(x is not None for x in flat(g))
    vals=[int(n>0)+sum(max(0,segments(s,r)-1)for s in g.values())for r in (1,2,3)]
    p=calc(g)
    assert vals[0]==p['within']
    return dict(n=n,minimum=vals,arbitrary=p['arbitrary'],exceptions=p['min_exceptions_26'])
def select(dic):
    cols=['lf_15','lf_19','lc_15','lc_19','lines','lines_second','lines_word2']
    return {k:variants(dic[k])for k in cols}
def runstress():
    x=read('initials.json');out={};gs={}
    for s in ['ZL','RF','IT','VT']:
        g,t=setups(s,x);gs[s]=g
        out[s]=dict(visible=select(g),power={k:power(g,t,k)for k in ('lf','lc','lines')}if s in ('ZL','RF')else {})
        for cls in ('pt','ptkf'):
            w={k:['*'if a in set(cls)else a for a in seq]for k,seq in g['lines'].items()}
            out[s]['visible']['combine_'+cls]=variants(w)
        z={k:[b if a in set('ptkf') else a for a,b in zip(seq,g['lines_second'][k])]for k,seq in g['lines'].items()}
        out[s]['visible']['skip_one']=variants(z)
    joint={}
    for k,u in gs['ZL'].items():
        z={}
        for p,q in u.items():
            rows=[g[k][p]for g in gs.values()]
            assert all(len(r)==len(q)for r in rows)
            z[p]=[r[0]if len(set(r))==1 else None for r in zip(*rows)]
        joint[k]=z
    out['joint']=select(joint)
    return out
if __name__=='__main__':
    d=runstress();(B/'stress.json').write_text(json.dumps(d,indent=1)+'\n')
    for k in ('ZL','RF'):
        print(k,'powers: ',d[k]['power']); print({a:b['minimum']for a,b in d[k]['visible'].items()})
    print('joint',d['joint'])

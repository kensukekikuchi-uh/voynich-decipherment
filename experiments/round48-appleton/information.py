"""Appendix D.2 conditional diagnostic on exactly the same ordered pairs.
No retrieval model, no fit to the original article's inaccessible formulas.
"""
from common import *
import random
from functools import lru_cache
from collections import Counter
@lru_cache(None)
def nlog(n):return n*math.log2(n)
def shape(count):
    return tuple(sorted(Counter(count.values()).items()))
def powers(bag):
    return math.prod(n**(n*t)for n,t in bag if n>1)
def sumlogs(bag):
    return math.fsum(t*nlog(n)for n,t in bag)
def dist(pairs):
    return shape(Counter(x for x,y in pairs)),shape(Counter(y for x,y in pairs)),shape(Counter(pairs))
def mi(pairs,exact=False):
    n=len(pairs)
    if n==0:return None
    a,b,j=dist(pairs)
    val=(nlog(n)+sumlogs(j)-sumlogs(a)-sumlogs(b))/n
    out=dict(n=n,mi=val,nLeft=sum(v for k,v in a),nRight=sum(v for k,v in b),nDistinctPairs=sum(v for k,v in j),
             singletonPairCount=dict(j).get(1,0))
    if exact:
        # R=N^N * prod n_ij^n_ij / (prod r_i^r_i * prod c_j^c_j).
        # I=log2(R)/N. Compare I > log2(K)+1/4 exactly for positive integers.
        u=(n**n*powers(j))**4;den=(powers(a)*powers(b))**4<<n
        def exceeds(k):return u>den*k**(4*n)
        key=max(1,math.ceil(2**(val-.25)))
        while exceeds(key):key+=1
        while key>1 and not exceeds(key-1):key-=1
        out['Kmin']=key
        out['arithmetic']={'left':a,'right':b,'joint':j}
        for k in [7,9,10]:
            assert (key>k)==exceeds(k)
            out['K'+str(k)]=dict(gapLB=val-math.log2(k),quarterImpossibility=exceeds(k))
    return out
def data(v,join,late,prose):
    known=[];positions=[];left=[]
    for r in records(v):
        if (late and not r.late)or(prose and r.kind!='P0'):continue
        start=len(known)
        for s in r.zones(join):
            prev=False
            for t in s:
                ok=simple(t)
                if ok:
                    if prev:left.append(len(known)-1)
                    known.append(t)
                prev=ok
        if len(known)>start:positions.append((start,len(known)))
    return known,positions,left
def pairsfrom(known,left):return [(known[i],known[i+1])for i in left]
def mapped(pairs,key):return [(key.get(x,0),key.get(y,0))for x,y in pairs]
def details(pairs):
    limited=[(x,y)for x,y in pairs if x in labels and y in labels]
    out=dict(raw=mi(pairs,True),restricted=mi(limited,True))
    for tag,smaller in [('Full',pairs),('Shown',limited)]:
        seven=mi(mapped(smaller,cls));nine=mi(mapped(smaller,labels))
        ref=out['raw'if tag=='Full'else 'restricted']
        if smaller:
            for z in seven,nine:
                z['loss']=ref['mi']-z['mi'];assert z['loss']>-1e-10
            if tag=='Shown':assert abs(nine['loss'])<1e-10
        out['phase'+tag]=seven;out['label'+tag]=nine
    return out
def shuffle(v,local,seed,ntrials=199):
    words,places,left=data(v,False,True,True)
    rng=random.Random(seed)
    real=mi(pairsfrom(words,left))['mi'];logs=[]
    for _ in range(ntrials):
        s=words.copy()
        if local:
            for i,j in places:
                temp=s[i:j];rng.shuffle(temp);s[i:j]=temp
        else:rng.shuffle(s)
        logs.append(mi(pairsfrom(s,left))['mi'])
    return dict(n=ntrials,seed=seed,observed=real,observedKmin=math.ceil(2**(real-.25)),low=min(logs),
                high=max(logs),median=sorted(logs)[ntrials//2],mean=math.fsum(logs)/ntrials,
                nullKminMin=math.ceil(2**(min(logs)-.25)),nullKminMax=math.ceil(2**(max(logs)-.25)),
                nAtLeast=sum(x>=real for x in logs),logs=logs)
def toy():
    # Seven disjoint classes, with i and j independent conditional on class.
    pairs=[((k,i),(k,j))for k in range(7)for i in range(5)for j in range(5)]
    t=mi(pairs,True);b=mi([(x[0],y[0])for x,y in pairs])
    assert abs(t['mi']-b['mi'])<1e-12 and abs(t['mi']-math.log2(7))<1e-12
    assert not t['K7']['quarterImpossibility']
    # Same classes but now mark index i is retained.
    direct=[((k,i),(k,i))for k in range(7)for i in range(5)]
    trigger=mi(direct,True)
    assert trigger['K7']['quarterImpossibility'] and abs(trigger['mi']-math.log2(35))<1e-12
    perm=[((5*k%7,4*i%5),(5*k%7,4*i%5)) for (k,i),y in direct]
    assert mi(perm,True)==trigger
    # Single-category degenerate pairs must not trigger a positive threshold.
    assert not mi([(0,1)]*4,True)['K7']['quarterImpossibility']
    return dict(independent=t,classes=b,echo=trigger)
def main():
    verify()
    result=dict(toy=toy())
    for v in editions[:-1]:
        for join,late,prose in product((False,True),repeat=3):
            known,positions,left=data(v,join,late,prose)
            ps=pairsfrom(known,left)
            key=v+('/join'if join else '/split')+('/later'if late else '/all')+('/P0'if prose else '/all')
            result[key]=details(ps)
            if prose and not join:
                m=result[key]
                print(key,[m['raw'][f]for f in ['n','mi','Kmin']],m['phaseFull']['mi'],m['restricted']['n'],m['phaseShown']['loss'],flush=True)
    for tag,local,seed in [('local',True,4801),('global',False,4802)]:
        d=shuffle('ZL',local,seed)
        print(tag,{k:round(x,6)for k,x in d.items()if k!='logs'},flush=True)
        result[tag]=d
    store('information.json',result)
if __name__=='__main__':main()

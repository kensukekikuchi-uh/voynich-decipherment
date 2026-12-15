"""Deterministic word equation search, allowing collisions between symbols.
A key shared by several panels is a necessary, not sufficient, condition for a reading.
No lookup table learned from the test panels is counted as an independent prediction.
"""
from shared import *
from itertools import permutations
from collections import defaultdict
from functools import lru_cache
CLASSES={'latin':('asia','europa','africa'),'double_f':('asia','europa','affrica'),'noah':('sem','iaphet','cham')}
VARIANTS={'one':(1,1),'expand':(1,None),'erase':(0,None)}
def solutions(pairs,mode):
    lower,upper=VARIANTS[mode]
    pairs=sorted(pairs,key=lambda p:(len(p[1]),-len(p[0])))
    # Sorting only changes traversal. If identical input strings have different targets,
    # no deterministic map exists, irrespective of the output alphabet.
    if len(set(pairs))!=len(dict(pairs)):return
    table={}
    def solve(i,k,off):
        if i==len(pairs):yield dict(table);return
        s,t=pairs[i]
        if k==len(s):
            if off==len(t):yield from solve(i+1,0,0)
            return
        c=s[k]
        if c in table:
            if t.startswith(table[c],off):yield from solve(i,k+1,off+len(table[c]))
            return
        remain=len(t)-off
        units=s[k:]
        same=units.count(c)
        floor=sum(len(table[a]) if a in table else lower for a in units if a!=c)
        cap=(remain-floor)//same
        if upper is not None:cap=min(cap,upper)
        for n in range(lower,cap+1):
            table[c]=t[off:off+n]
            yield from solve(i,k+1,off+n)
            del table[c]
    yield from solve(0,0,0)
def apply(table,words):return tuple(''.join(table[c] for c in w) for w in words)
def test(train,test,targets,mode,direction):
    # Source/target are tuples in congruent sector order. A reflected test permutes
    # the sectors before entering this function, keeping the names in geometric order.
    x,y=(train,targets) if direction=='decode' else (targets,train)
    tx,ty=(test,targets) if direction=='decode' else (targets,test)
    initial=tuple(zip(x,y))
    query=initial+tuple(zip(tx,ty))
    unseen=set(''.join(tx))-set(''.join(x))
    n=0;certain=not bool(unseen)
    for K in solutions(initial,mode):
        n+=1
        if certain and apply(K,tx)!=ty:
            certain=False
    if n==0:return dict(train_keys=0)
    witness=next(solutions(query,mode),None)
    item=dict(train_keys=n,unseen=''.join(sorted(unseen)),forced_correct=certain,feasible=witness is not None)
    if witness is not None:
        assert apply(witness,x)==y and apply(witness,tx)==ty
        item['example']=witness
    if certain:assert witness is not None
    return item
def audit(trainset,testset):
    # Each possible intact word of the half is tested. Repeated spellings are not
    # counted as independent solutions. Each full joined row order is also checked.
    byclass={}
    for name,targets in CLASSES.items():
        for d in ['encode','decode']:
            for mode in VARIANTS:
                ident=name+'/'+d+'/'+mode
                item={'train_compatible':[],'joint':{},'forced':{},'train_key_counts':{}}
                for term,train in trainset.items():
                    for placement,test_words in testset.items():
                        res=test(train,test_words,targets,mode,d)
                        if res['train_keys']:
                            item['train_key_counts'][term]=res['train_keys']
                            if term not in item['train_compatible']:item['train_compatible'].append(term)
                            if res['feasible']:
                                item['joint'].setdefault(placement,[]).append(term)
                                item.setdefault('witnesses_one_per_placement',{}).setdefault(placement,
                                     dict(reference=term,key=res['example'],unseen=res['unseen']))
                            if res['forced_correct']:item['forced'].setdefault(placement,[]).append(term)
                byclass[ident]=item
    return byclass
def diagnostics():
    # Reversible substitution on normalized Latin is a detector control, not a decipherment.
    a=CLASSES['latin']
    key={k:chr(97+i) for i,k in enumerate(sorted(set(''.join(a))),start=4)}
    b=apply(key,a)
    check={}
    for direction in ['encode','decode']:
        x=test(b,b,a,'one',direction)
        y=test(b,(b[0],b[2],b[1]),a,'one',direction)
        assert x['train_keys']==1 and x['forced_correct'] and not y['feasible']
        check[direction]={'positive':x,'exchanged_quarters':y}
    # Non-erasing variable output, erasing variable output, conflicting duplicate,
    # and non-injective positive and negative controls.
    for s,t,mode,want in [('abaa','abbaa','expand',True),('abab','aa','erase',True),
                          ('abab','aa','expand',False),('ab','cc','one',True),('aa','ab','one',False)]:
        got=next(solutions([(s,t)],mode),None)
        assert (got is not None)==want,(s,t,mode,want)
    return check
if __name__=='__main__':print(diagnostics())

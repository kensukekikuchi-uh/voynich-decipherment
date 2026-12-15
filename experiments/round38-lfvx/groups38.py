from checks38 import *
from itertools import combinations
from math import comb,prod
def solve(code,mode='primary',hide_later=False,parser=parse):
    mandate=required-({'qokeolo','qokeechom','qokchedy'}if hide_later else set())
    d=defaultdict(list)
    for k,q in parser('ZL',code).items():
        for j,w in enumerate(q):
            if w.startswith('qok'):d[w].append((k,q,j,w))
    rows=sum(d.values(),[])
    broad=set(d)
    pool=broad-banned if mode=='primary' else broad
    assert mandate<=pool
    fields=['token_n',*ad]
    goal=getgoal()
    full=score38(rows,pool)
    budget=tuple(full[k]-goal[k]for k in fields)
    take=len(pool)-goal['type_n']
    assert min(budget)>=0 and take>=0
    signatures={}
    for w in pool-mandate:
        cost=score38(d[w],{w})
        seq=tuple(cost[k]for k in fields)
        if all(a<=b for a,b in zip(seq,budget)):signatures[w]=seq
    # Bin types sharing the full additive profile. A member of each
    # bin may interact non-additively, so do not infer the nonlinear
    # check from the count in the bin alone.
    names=defaultdict(list)
    for w,seq in sorted(signatures.items()):names[seq].append(w)
    LP=defaultdict(set);FP=defaultdict(set)
    for k,q,j,w in rows:
        if w in pool:LP[k].add(w);FP[k.split('.')[0]].add(w)
    MATES={}
    for markers,name in [(LP,'loci'),(FP,'faces')]:
        gap=full[name]-goal[name]
        # If any member is guaranteed retained, a row cannot be lost.
        lost=Counter(tuple(sorted(s))for s in markers.values()if s<=set(signatures))
        single=Counter()
        for a,n in lost.items():
            if len(a)==1:single[a[0]]+=n
        shared=[(frozenset(a),n)for a,n in lost.items()if len(a)>1]
        MATES[name]=(gap,single,shared)
    Q=[]
    for n in (3,2):
        each=defaultdict(int)
        for b,(k,q,j,w)in enumerate(rows):
            if j+n<=len(q)and all(v in pool for v in q[j:j+n]):
                for r in q[j:j+n]:each[r]|=1<<b
        Q.append((full['self_'+str(n)]-goal['self_'+str(n)],each))
    def good(loss):
        for n,marks in Q:
            bits=0
            for w in loss:bits|=marks[w]
            if bits.bit_count()!=n:return False
        miss=set(loss)
        for n,sing,shared in MATES.values():
            rem=n-sum(sing[w]for w in loss)
            if rem<0 or sum(c for s,c in shared if s<=miss)!=rem:return False
        return True
    valid=[];visited=0;additive=0;sign=0
    def visit(needed,cost,reps,chosen):
        nonlocal visited,additive,sign
        visited+=1
        if not needed:
            if any(cost):return
            sign+=1
            additive+=prod(comb(len(names[s]),count) for s,count in chosen)
            for part in product(*(combinations(names[s],n)for s,n in chosen)):
                loss=sum(part,())
                if good(loss):valid.append(sorted(broad-pool|set(loss)))
            return
        if cost[0]<needed:return
        terms=[v for v in reps if all(i<=j for i,j in zip(v,cost))]
        if sum(len(names[v])for v in terms)<needed:return
        choices=[]
        for j,n in enumerate(cost):
            if n==0:continue
            opt=sorted(a[j]for a in terms for _ in names[a])
            if sum(opt[-needed:])<n or sum(opt[:needed])>n:return
            choices.append((sum(bool(x[j])for x in terms),j))
        i=min(choices)[1]
        excluded=set()
        for v in terms:
            if not v[i]:continue
            excluded.add(v)
            nxt=[r for r in terms if r not in excluded]
            for n in range(1,min(needed,len(names[v]),min(j//k for k,j in zip(v,cost)if k))+1):
                visit(needed-n,tuple(t-n*p for p,t in zip(v,cost)),nxt,chosen+[(v,n)])
    visit(take,budget,sorted(names),[])
    valid.sort()
    assert len(set(map(tuple,valid)))==len(valid)
    for ss in valid[::max(1,len(valid)//10)]:
        assert score38(rows,broad-set(ss))==goal
    h=hc(json.dumps(valid))
    if not hide_later and code!='IVraw':
        confirm=json.load(open('fast.json'))[mode][code]
        assert confirm['solutions_sha256']==h and confirm['passed_additive']==additive
    counts=Counter(w for s in valid for w in s)
    always_included=sorted(broad-set(counts))if valid else []
    always_excluded=sorted(w for w,n in counts.items()if n==len(valid))
    ambiguous={w:counts[w]for w in sorted(counts)if counts[w]<len(valid)}
    weighted=Counter({role:sum(len(d[w])for w in terms)for role,terms in zip(['all','some','none'],[always_included,ambiguous,always_excluded])})
    return dict(visited=visited,groups=len(names),n_profiles_passed=sign,additive=additive,n=len(valid),sha256=h,
         always_excluded=always_excluded,always_included=always_included,ambiguous_excluded=ambiguous,token_counts=weighted)
if __name__=='__main__':
    out={m:{k:solve(k,m)for k in ('bbfjb','bbfjj','bbfbj')}for m in ('primary','overlap')}
    out['postdiction_bbfjj']=solve('bbfjj','primary',True)
    print(json.dumps(out,indent=1))

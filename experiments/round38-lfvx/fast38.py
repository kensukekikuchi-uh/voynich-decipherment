from checks38 import *
import math
from itertools import combinations
def search(code,mode,goal=None,witness=None):
    d=defaultdict(list)
    for k,q in parse('ZL',code).items():
        for j,w in enumerate(q):
            if w.startswith('qok'):d[w].append((k,q,j,w))
    rows=sum(d.values(),[])
    broad=set(d)
    pool=broad-banned if mode=='primary' else broad
    assert required<=pool
    g={w:score38(v,{w})for w,v in d.items()}
    if goal is None: goal=getgoal()
    full=score38(rows,pool)
    keys=['token_n',*ad]
    budget=tuple(full[k]-goal[k]for k in keys)
    take=len(pool)-goal['type_n']
    assert take>=0 and min(budget)>=0
    c={w:tuple(g[w][k] for k in keys)for w in pool-required}
    # Fast nonlinear step: lost faces/loci have ALL their types omitted;
    # lost adjacent pairs/triples have ANY one of their types omitted.
    masks={2:defaultdict(int),3:defaultdict(int)}
    L=defaultdict(set);F=defaultdict(set)
    for k,q,j,w in rows:
        if w not in pool:continue
        L[k].add(w); F[k.split('.')[0]].add(w)
    for r in [2,3]:
        mm=masks[r]
        for bit,(k,q,j,w) in enumerate(rows):
            if j+r<=len(q) and all(a in pool for a in q[j:j+r]):
                for v in q[j:j+r]:mm[v]|=1<<bit
    fsets=[s for s in F.values() if not s&required]
    lsets=[s for s in L.values() if not s&required]
    def accept(out):
        dropped=set(out)
        for r in [2,3]:
            bit=0
            for w in out:bit|=masks[r][w]
            if bit.bit_count()!=full['self_'+str(r)]-goal['self_'+str(r)]:return False
        if sum(s<=dropped for s in fsets)!=full['faces']-goal['faces']:return False
        if sum(s<=dropped for s in lsets)!=full['loci']-goal['loci']:return False
        return True
    visited=0;valid=[];passed=0;acc={}
    def visit(rem,b,words,out):
        nonlocal visited,passed
        visited+=1
        if not rem:
            if any(b):return
            passed+=1
            if accept(out):valid.append(sorted(broad-pool|set(out)))
            return
        if b[0]<rem:return
        possible=[w for w in words if all(v<=target for v,target in zip(c[w],b))]
        if len(possible)<rem:return
        choices=[]
        for j,target in enumerate(b):
            vals=sorted(c[w][j] for w in possible)
            if sum(vals[-rem:])<target or sum(vals[:rem])>target:return
            if target>0:choices.append((sum(bool(x)for x in vals),j))
        # Every completion must include some type contributing to a positive
        # deficit j. Branch on its first contributing type; retain every other
        # type contributing zero, and no earlier type contributing to j.
        _,j=min(choices)
        forbidden=set()
        for w in possible:
            if c[w][j]:
                forbidden.add(w)
                visit(rem-1,tuple(v-u for v,u in zip(b,c[w])),[v for v in possible if v not in forbidden],out+[w])
    if witness is None:visit(take,budget,sorted(c),[])
    else:
        # Real planted program: additionally provide transparent restricted domain
        # with 5 true omissions plus 7 SHA-ordered allowed decoys. Check enumeration
        # against all C(12,5) subsets, no uniqueness assumed.
        wds=sorted(set(witness)|set(sorted(set(c)-set(witness),key=lambda w:hc('decoy'+w))[:7]))
        visit(take,budget,wds,[])
        asflat=sorted(sorted(broad-pool|set(xx))for xx in combinations(wds,take)if score38(rows,pool-set(xx))==goal)
        assert sorted(valid)==asflat and sorted(set(witness)|broad-pool)in valid
        return dict(brute_instances=math.comb(len(wds),take),brute_passed=len(asflat))
    if valid:
        for w in [valid[0],valid[-1]]:assert score38(rows,broad-set(w))==goal
    if mode=='primary'and code=='bbfjb':
        jj=ad.index('right.shedy')+1
        for w in sorted(c):
            if not c[w][jj]:continue
            bad=[k for k,target in zip(keys,budget)if g[w][k]>target]
            acc[w]=dict(failed_by=bad,nshedy=g[w]['right.shedy'],nchedy=g[w]['left.chedy'],
               details=[(k,j+1) for k,q,j,y in d[w]if not bad and ((j+1<len(q)and q[j+1]=='shedy') or (j>0 and q[j-1]=='chedy'))])
    return dict(remove_n=take,domain=len(c),raw_size=math.comb(len(c),take),visited=visited,
                passed_additive=passed,passed_all=len(valid),exclude_exact=(sorted(valid)if len(valid)<32 else sorted(valid)[:2]),excluded_always=(sorted(set.intersection(*map(set,valid)))if valid else []),solutions_sha256=hc(json.dumps(sorted(valid))),right_shedy_optional=acc)
if __name__=='__main__':
    y=json.loads(Path('checks.json').read_text())
    out={mode:{k:search(k,mode)for k in opts}for mode,opts in y['not_excluded'].items()}
    y=y['trials']['bbfjb']['positive']
    out['positive']=search('bbfjb','primary',Counter(y['goal']),y['omit'])
    print(json.dumps(out,indent=1))


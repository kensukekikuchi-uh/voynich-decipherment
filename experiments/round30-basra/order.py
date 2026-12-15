"""Conditioned order checks; no SciPy/shuffle or chapter remapping."""
import os,re,json,math,itertools
from pathlib import Path
from collections import Counter
from functools import lru_cache
src=Path(os.environ['VOY_MARG_DATA'])
def read():
    L=(src/'m30paper7.md').read_text().splitlines()
    A={}
    for i in range(859,883):
        cells=[k.strip() for k in L[i-1].split('|')[1:-1]]
        if not cells[0].isdecimal():continue
        assert len(cells)==6
        b=re.search(r'BM Ch\.(\d+)(?:[/-](\d+))?',cells[4])
        assert b or cells[4].startswith('AH ')
        A[cells[1]]=(cells[2].strip(chr(96)),tuple(int(k) for k in b.groups() if k) if b else (None,))
    assert len(A)==23 and len([1 for w,c in A.values() if c[0]])==20
    return A

def inv(A,B):return sum(i>j for i in A for j in B)
def within(A):return sum(i>j for i,j in itertools.combinations(A,2))
# Interleave a indistinct smaller units and b indistinct larger units.
# End with larger (0 new inversions) or smaller (b new inversions).
@lru_cache(None)
def f(a,b):
    if not a or not b:return {0:1}
    X=Counter(f(a,b-1));X.update({d+b:n for d,n in f(a-1,b).items()})
    return dict(X)
@lru_cache(None)
def regular(counts):
    dist={0:1};n=0
    for c in counts:
        tmp=Counter()
        for j,m in f(n,c).items():
            for k,s in dist.items():tmp[j+k]+=m*s
        dist=tmp;n+=c
    assert sum(dist.values())==math.factorial(n)//math.prod(map(math.factorial,counts))
    return dist

def blocks(B):
    # Append a given final recto/verso block exactly once.
    n=len(B)
    add=[[inv(x,y) for y in B] for x in B]
    intern=list(map(within,B))
    dist=[{0:1}]
    for S in range(1,1<<n):
        t=Counter()
        for j in range(n):
            if not (1<<j)&S:continue
            U=S^(1<<j); delta=intern[j]+sum(add[i][j] for i in range(n) if U&(1<<i))
            for d,w in dist[U].items():t[delta+d]+=w
        dist.append(t)
    assert sum(dist[-1].values())==math.factorial(n)
    return dist[-1]
def pr(D,c):
    a=sum(n for d,n in D.items() if d<=c);b=sum(D.values());return [a,b,a/b]
def test():
    # Distinct mixtures of ties and nonempty pairs: validate code with enumeration.
    for B in ([[2],[2,1],[3,2]],[[3,4],[4,1],[2,2],[1]]):
        a=sum(B,[])
        assert regular(tuple(sorted(Counter(a).values())))==Counter(within(z) for z in set(itertools.permutations(a)))
        assert blocks(B)==Counter(within(sum(b,[])) for b in itertools.permutations(B))
def run():
    test()
    A=read();out=[];repeat={}
    for values in itertools.product(*(v for w,v in A.values())):
        blk={};seq=[]
        for p,x in zip(A,values):
            k=blk.setdefault(p[:-1],[])
            if x:k.append(x);seq.append(x)
        D=within(seq);C=within(seq[::-1]); total=math.comb(len(seq),2)
        lengths=[]
        for j,x in enumerate(seq):
            lengths.append(1+max((lengths[i] for i in range(j) if seq[i]<x),default=0))
        rank=tuple(sum(y<x for y in seq) for x in seq)
        if rank not in repeat:
            repeat[rank]=pr(blocks(list(blk.values())),D)
        # Spearman descriptive only; ties average.
        r=[x+(1+seq.count(y))/2 for x,y in zip(rank,seq)]; r=[k-(len(seq)+1)/2 for k in r]
        j=[k-(len(seq)-1)/2 for k in range(len(seq))]
        rho=sum(x*y for x,y in zip(r,j))/math.sqrt(sum(x*x for x in r)*sum(y*y for y in j))
        out.append(dict(named_choices={p:x for p,x in zip(A,values) if len(A[p][1])>1},
            seq=seq,pair_count=total,C=C,D=D,ties=total-D-C,gamma=(C-D)/(C+D),tau_a=(C-D)/total,
            spearman_descriptive=rho,strict_LIS=max(lengths),plus1_after_AH_removed=sum(y==x+1 for x,y in zip(seq,seq[1:])),
            plus1_without_skip=sum(x is not None and y==x+1 for x,y in zip(values,values[1:])),
            ungrouped=pr(regular(tuple(sorted(Counter(seq).values()))),D),
            leaves=len(blk),physical_blocks=repeat[rank]))
    assert len(out)==8
    Path('order.json').write_text(json.dumps(out,indent=2)+'\n')
    for r in out:print(r['named_choices'],r['C'],r['D'],round(r['tau_a'],4),round(r['spearman_descriptive'],4),r['strict_LIS'],r['plus1_after_AH_removed'],round(r['ungrouped'][2],6),round(r['physical_blocks'][2],6))
if __name__=='__main__':run()

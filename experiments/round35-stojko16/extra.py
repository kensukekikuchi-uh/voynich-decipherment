"""Post-declared exact named-page permutation calculation; no alternate verbal markers."""
from compare import *
def issub(a,b):
    it=iter(b)
    return all(x in it for x in a)
def extra(f):
    q=target();sets=[sorted(set(itertools.permutations(x)))for x in q]
    sets=[[''.join(v)for v in a]for a in sets]
    n=math.prod(map(len,sets))
    assert n==37800
    rows=transcrit(f)[0]['f15v'][:7]
    ys=[t for i,t in rows]; raw=[issub(x,y)for x,y in zip(q,ys)]
    y=''.join(ys)
    assert len(y)>sum(map(len,q))
    # D(x,y)>=len(y)-len(x), equality iff x subsequence of y.
    rowhits=[sum(issub(v,z)for v in choices)for choices,z in zip(sets,ys)]
    hits=sum(issub(''.join(opt),y)for opt in itertools.product(*sets))
    # DP as independent count of nearest-end states after matching given row variants.
    paths={0:1}
    for ss in sets:
        cur=collections.Counter()
        for i,nn in paths.items():
            for st in ss:
                at=i
                for c in st:
                    j=y.find(c,at)
                    if j==-1:break
                    at=j+1
                else:cur[at]+=nn
        paths=cur
    assert sum(paths.values())==hits
    # Specific literal numeric P0 1..12 panels (different from first 12 P0 in file)
    subset={}
    for p,allr in pages(f).items():
        byid=dict(allr)
        if all(str(i)in byid for i in range(1,13)):
            subset[p]=rowtest([box(byid[str(i)])for i in range(1,13)])['pass']
    return {'row_sizes':[len(s)for s in sets],'all':n,'row_subsequence':raw,'named_global_min':len(y)-sum(map(len,q)),'global_hit':hits,'row_hits':rowhits,'rowwise_joint':math.prod(rowhits),'literal_1_to_12':{'N':len(subset),'passed':[p for p,v in subset.items()if v]}}
if __name__=='__main__':
    provenance()
    print(json.dumps({f:extra(f)for f in sources},indent=2))

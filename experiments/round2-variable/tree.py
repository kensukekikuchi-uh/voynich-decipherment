"""Enumerate all prefix-free dictionaries by line-boundary propagation.
Unused leaves irrelevant; no depth limit is imposed unless explicitly supplied.
Any incorrect proof transcript will be detected by verify_tree.py, which reconstructs frontiers.
"""
from base import *
from dataclasses import replace
from functools import partial
def alternate(rows):
    # Sole targeted input sensitivity: ck not followed by h in f68v2.2. Different published readings.
    assert sha('IT2a-n.txt')=='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'
    assert sha('RF1b-e.txt')=='e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'
    for fn in ('IT2a-n.txt','RF1b-e.txt','RF1b-er.txt'):
        s=next(x for x in Path(fn).read_text('latin-1').splitlines()if x.startswith('<f68v2.2,'))
        assert '.qokeey.shekeey.dal.'in s
    ans=[]
    for row in rows:
        if (row.page,row.loc)==('f68v2','2'):
            assert '.qokeey.shckeey.dal.'in row.render()
            row=replace(row,raw=row.raw.replace('shckeey','shekeey'))
        ans.append(row)
    assert metadata(rows)==metadata(ans)
    return ans
def next_edges(raw,leaf,internal):
    i=0
    while i<len(raw):
        j=i+1
        while raw[i:j]in internal:
            j+=1
            if j>len(raw):raise ValueError('premature end of stream')
        if raw[i:j]not in leaf:return raw[i:j],raw[j:j+1] or '$'
        i=j
    return None
def decode(raw,internal):
    i=0;v=[]
    while i<len(raw):
        j=i+1
        while raw[i:j]in internal:
            j+=1
            if j>len(raw):return None
        v.append(raw[i:j]);i=j
    return tuple(v)
def walk(rows,cap=23,depth=None,node_budget=200000):
    data=sorted((r.raw for r in rows),key=lambda s:(len(s),s))
    solutions=[];stats=C.Counter()
    def visit(leaf,internal):
        stats['nodes']+=1
        if stats['nodes']>node_budget:raise RuntimeError('enumeration incomplete')
        fringe=C.defaultdict(set);occ=C.Counter()
        for idx,raw in enumerate(data):
            try:e=next_edges(raw,leaf,internal)
            except ValueError:
                stats['truncated']+=1
                return {'truncated_index':idx}
            if e is not None:
                k,c=e;fringe[k].add(c);occ[k]+=1
        lower=len(leaf)+len(fringe)
        if lower>cap:
            stats['pruned']+=1
            return {'overflow':lower}
        if not fringe:
            freq=C.Counter(u for s in data for u in decode(s,internal))
            assert set(freq)==leaf
            n=sum(freq.values());S=sum(map(len,data))
            solution={'internal':sorted(internal),'leaf':sorted(leaf),'observed':dict(sorted(freq.items())),
                      'types':len(freq),'occurrences':n,'raw':S,'longest':max(map(len,freq)),
                      'multi_fraction':sum(len(x)*c for x,c in freq.items() if len(x)>1)/S,'ratio_units_per_raw':n/S}
            solutions.append(solution)
            return {'solution':len(solutions)-1}
        forced=[x for x,ch in fringe.items() if '$' in ch or (depth is not None and len(x)>=depth) or lower-1+len(ch)>cap]
        if forced:
            stats['forced']+=1
            return {'must':sorted(forced),'after':visit(leaf|set(forced),internal)}
        choice=max(fringe,key=lambda k:(len(fringe[k]),occ[k],k))
        stats['branches']+=1
        return {'choice':choice,'stop':visit(leaf|{choice},internal),'extend':visit(leaf,internal|{choice})}
    proof=visit(set(),set())
    return dict(cap=cap,depth_limit=depth,layout=metadata(rows),stats=dict(stats),
                solutions=solutions,proof=proof)
def show(tag,z):
    sol=z['solutions'];print(tag,len(sol),z['stats'],'max depth',max((x['longest']for x in sol),default=None),
          'max fraction',max((x['multi_fraction']for x in sol),default=0),flush=True)
    print([s['internal'] for s in sol[:20]],flush=True)
if __name__=='__main__':
    for k,r in [('literal',take()),('variant',alternate(take()))]:
        x=walk(r);show(k,x);write(HOME/('tree_'+k+'.json'),x)
        # Cross-check length-two frontier enumeration against a different exhaustive implementation.
        scan2=scan(r)
        assert {tuple(sorted(z['internal']))for z in x['solutions']if z['longest']<=2}=={tuple(sorted(z))for z in scan2['parses']}


"""Necessary chapter boundary constraints allowing any number of paragraphs per bath."""
from bisect import bisect_left,bisect_right
from pathlib import Path
from collections import Counter, defaultdict
import json,random
from expansion import D,orders,windows
from itertools import accumulate,combinations
P=json.loads(Path("paragraphs.json").read_text())
readings={'bound':list(range(75,85)),'LD1':[77,82,78,81,75,84,76,83,79,80],
         'LD2':[76,83,77,82,79,80,75,84,78,81],'sequential':[75,84,76,83,77,82,78,81,79,80]}
def pages(r):return [f'f{p}{h}' for p in readings[r] for h in 'rv']
def initials():
    required={name:max(Counter(row[0] for row in L).values()) for name,_,L in windows(D['edition']['case'])}
    observed={}
    for src in P:
        first=[doc[0] for doc in D[src]['exact'].values()]
        limit=max(Counter(t for t in first if t).values())+first.count(0)
        observed[src]=dict(unknown=first.count(0),max_same=limit,
          windows_not_removed=[k for k,v in required.items() if v<=limit])
    return dict(needed=required,transcriptions=observed)
def model(docs,pars,ends=True):
    # docs = list of lists, or [] for a missing passage (one paragraph minimum)
    # pars = list of [length, first-symbol-id or 0, last-symbol-id or 0, ...]
    n=len(pars); q=len(docs); ns=[max(1,len(u)) for u in docs]
    starts=[p[1] for p in pars]+[-1];stops=[-1]+[p[2] for p in pars]
    acc=[0]+list(accumulate(p[0] for p in pars))
    r=defaultdict(list)
    for i,u in enumerate(docs):
        if u:r['f',u[0]].append(i)
        if u and ends:r['l',u[-1]].append(i+1)
    groups=[(starts if side=='f' else stops,indices) for (side,k),indices in r.items() if len(indices)>1]
    seen=0
    def solve(dom,rest):
        nonlocal seen
        seen+=1
        # Forward lower and backward upper bounds on the chain x_i >= x_prev + minimum length.
        while True:
            changed=False
            for j in range(q):
                d=dom[j+1]; low=acc[dom[j][0]]+ns[j]
                if acc[d[0]]<low:
                    dom[j+1]=[t for t in d if acc[t]>=low]
                    if not dom[j+1]:return None
                    changed=True
            for j in range(q-1,-1,-1):
                d=dom[j];high=acc[dom[j+1][-1]]-ns[j]
                if acc[d[-1]]>high:
                    dom[j]=[t for t in d if acc[t]<=high]
                    if not dom[j]:return None
                    changed=True
            branch=None
            for h in rest:
                tag,idxs=groups[h]
                # An unknown at one site is compatible with every possible value.
                common=None;pool=set()
                for j in idxs:
                    vals={tag[t] for t in dom[j]}
                    pool.update(vals)
                    if 0 in vals:continue
                    common=vals if common is None else common&vals
                if common is not None:
                    if not common:return None
                    for j in idxs:
                        row=[t for t in dom[j] if tag[t]==0 or tag[t] in common]
                        if not row:return None
                        if len(row)<len(dom[j]):dom[j]=row;changed=True
                else:common=pool
                if len({tag[dom[j][0]] for j in idxs if tag[dom[j][0]]})>1:
                    # The earliest ordered combination fails this group. Split by shared value,
                    # each branch retaining sites that can instead be an unreadable wildcard.
                    candidate=(len(common),h,sorted(common))
                    if branch is None or candidate[:2]<branch[:2]:branch=candidate
            if not changed:break
        if branch is None:return [row[0] for row in dom]
        _,h,options=branch;tag,idxs=groups[h]
        for w in options:
            sub=dom.copy()
            for k in idxs:sub[k]=[t for t in dom[k] if tag[t] in (0,w)]
            if all(sub[k] for k in idxs):
                y=solve(sub,[h2 for h2 in rest if h2!=h])
                if y is not None:return y
        return None
    cut=solve([list(range(n+1)) for _ in range(q+1)],list(range(len(groups))))
    if cut is not None:
        assert len(cut)==len(docs)+1
        assert all(acc[j]-acc[i]>=m for i,j,m in zip(cut,cut[1:],ns))
        assert all(len({tags[cut[k]] for k in ix if tags[cut[k]]})<=1 for tags,ix in groups)
    return dict(possible=cut is not None,boundaries=cut,search_nodes=seen,repeated_groups=len(groups))
def brute(docs,pars,ends):
    for cuts in combinations(range(len(pars)+1),len(docs)+1):
        seen=defaultdict(set)
        for d,i,j in zip(docs,cuts,cuts[1:]):
            if sum(t[0] for t in pars[i:j])<max(1,len(d)):break
            if d:
                if pars[i][1]:seen['f',d[0]].add(pars[i][1])
                if ends and pars[j-1][2]:seen['l',d[-1]].add(pars[j-1][2])
        else:
            if all(len(vals)<=1 for vals in seen.values()):return True
    return False
def verify():
    rr=random.Random(14603);yes=0;no=0
    for k in range(700):
        docs=[[rr.randrange(1,4) for x in range(rr.randrange(0,5))] for j in range(rr.randrange(2,7))]
        pars=[[rr.randrange(1,5),rr.randrange(5),rr.randrange(5)] for j in range(rr.randrange(3,10))]
        for end in [False,True]:
            check=brute(docs,pars,end)
            assert model(docs,pars,end)['possible']==check
            yes+=check;no+=not check
    for order in orders.values():
        docs=[D['edition']['case'].get(str(i),[]) for i in order]
        pp=[]
        for doc in docs:
            head=doc[0] if doc else 0
            tail=doc[-1] if doc else 0
            pp.append([max(1,len(doc)),head,999])
            pp.append([rr.randrange(1,5),999,tail])
        assert model(docs,pp)['possible']
    return dict(random_exhaustive_yes=yes,random_exhaustive_no=no,constructed_positive=2)
def test():
    out={'tests':verify(),'first':initials(),'layouts':readings,'results':{}}
    print(out['tests'],out['first'],flush=True)
    for src,pp in P.items():
        # Same end-marker groupings for lower/case; use case to be generous.
        g={}
        for r in readings:
            pars=[t for pg in pages(r) for t in pp[pg]]
            for order,seq in orders.items():
                docs=[D['edition']['case'].get(str(i),[]) for i in seq]
                for ends in [False,True]:
                    row=model(docs,pars,ends)
                    g[r+'_'+order+('_both' if ends else '_start')]=row
        out['results'][src]=g
        print(src,[(k,v['search_nodes']) for k,v in g.items() if v['possible']],max(v['search_nodes'] for v in g.values()),flush=True)
    return out
if __name__=="__main__":
    out=test()
    Path('bifolia.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')


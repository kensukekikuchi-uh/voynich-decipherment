"""Check exact fit extrema with *no scipy*, no solver status, and no LP variables inferred.
No assertion below depends on floating arithmetic. Run without -O.
"""
from grid import ALPHA,DECK,table,grids,TRAIN,TEST,SIGNS,export
from audit import grouped
from itertools import product
from collections import Counter,defaultdict
from pathlib import Path
import json
assert __debug__
# Independent segmentation: scan cut positions and compare literal column dictionaries.
def breaks(w,drop):
    out=[]
    for j in range(1,len(w)):
        out.append((w[:j],w[j:]))
        if drop and j>1 and w[0]=='o':out.append((w[1:j],w[j:]))
    return out
tab=table();h=defaultdict(set);t=defaultdict(set)
for k in DECK:
    for a in ALPHA:
        h[tab['prefix',k,a]].add(a);t[tab['suffix',k,a]].add(a)
def em(w):
    return {p+q for a,b in breaks(w,False)for p in h.get(a,())for q in t.get(b,())}
def upper(rows,choices,kind):
    # A feasible witness bounds minimum exceptions from above.
    col=defaultdict(set);back=defaultdict(set)
    r={(s,j+1):(a,w)for s,j,a,w in rows};assert len(r)==len(rows)
    for s,j,p,q in choices:
        a,w=r.pop((s,j))
        if kind=='rekey':
            assert p in ALPHA and q in ALPHA and len(p)==len(q)==1 and p+q in em(w)
        else:assert (p,q) in breaks(w,kind=='freeo')
        for z in (0,1):
            x=(p,q)[z];col[z,a[z]].add(x);back[z,x].add(a[z])
    if kind=='rekey':
        assert all(len(x)==1 for x in [*col.values(),*back.values()])
    else:assert all(len(x)<=6 for x in col.values())
    return len(r)
def colourproof(rows,achieved):
    # A vertex stands for one entire row decoding. A clique is exactly a set that
    # extends to two permutations since each chosen side is a partial bijection.
    verts=[(i,a,v)for i,(*_,a,w) in enumerate(rows)for v in sorted(em(w))]
    n=len(verts);marks=[0]*n
    for x,(i,a,v)in enumerate(verts):
        for y in range(x):
            j,b,z=verts[y]
            if i!=j and (a[0]==b[0])==(v[0]==z[0]) and (a[1]==b[1])==(v[1]==z[1]):
                marks[x]|=1<<y;marks[y]|=1<<x
    nodes=0
    def no_larger(rem,target):
        nonlocal nodes
        nodes+=1
        assert target>0
        if rem.bit_count()<target:return
        # Greedily partition potential vertices into independent colour classes.
        order=[];col=0;u=rem
        while u:
            col+=1;q=u
            while q:
                b=q&-q;v=b.bit_length()-1
                u^=b;q=(q^b)&~marks[v];order.append((col,v))
        for ub,v in reversed(order):
            if ub<target:return
            # Include v. Exclude v on next loop. Previous colors stay proper.
            no_larger(rem&marks[v],target-1)
            rem^=1<<v
    no_larger((1<<n)-1,achieved+1)
    return dict(vertices=n,proof_nodes=nodes)
def lower(rows,proof,free,K=6):
    edges=[]
    for s,j,a,w in rows:
        edges.append([(('L'+a[0],p),('R'+a[1],q))for p,q in breaks(w,free)])
    allparts=set(u for ee in edges for e in ee for u in e)
    def descend(node,take,skip):
        assert not take&skip
        left={t:K-sum(b==t for b,x in take)for t,_ in allparts}
        assert min(left.values(),default=K)>=0
        if isinstance(node,dict):
            item=tuple(node['atom'])
            assert item in allparts and item not in take|skip and left[item[0]]>0
            a,b=descend(node['on'],take|{item},skip),descend(node['off'],take,skip|{item})
            return min(a[0],b[0]),a[1]+b[1]
        if not node:return (0,1)
        Q,B,marks=node
        assert type(Q)is int and Q>=1 and len(B)==len(rows)
        assert all(type(i)is int and 0<=i<=Q for i in B)
        cost=Counter();W=Counter()
        for i,k,u,v in marks:
            assert 0<=i<len(rows)and type(v)is int and v>0 and (k,u)in allparts
            assert (i,(k,u))not in W
            W[i,(k,u)]=v;cost[k,u]+=v
        allow={u for u in allparts if u in take or (u not in skip and left[u[0]])}
        for i,options in enumerate(edges):
            for x,y in options:
                if x in allow and y in allow:assert B[i]<=W[i,x]+W[i,y]
        # A forced chunk is charged once; in addition the remaining cap times
        # the largest weight of any other permitted chunk of that same cell.
        exp=sum(cost[u] for u in take)
        for k,C in left.items():
            exp+=C*max((cost[u]for u in allow-take if u[0]==k),default=0)
        return (max(0,(sum(B)-exp+Q-1)//Q),1)
    return descend(proof,set(),set())
def main():
    A=json.loads(Path('achieved.json').read_text())
    B=json.loads(Path('lower.json').read_text())
    if Path('extra.json').exists():
        E=json.loads(Path('extra.json').read_text())
        assert not set(B)&set(E);B.update(E)
    out={}
    for title,rows in grouped():
        if '/planted/'in title or '/raw/'in title:continue
        stats=dict(n=len(rows),literal_incompatible=sum(a not in em(w)for _,__,a,w in rows),
            literal_ambiguous_compatible=sum(a in em(w) and len(em(w))>1 for _,__,a,w in rows),
            literal_missing=sum(not em(w)for _,__,a,w in rows))
        for kind in ('rekey','literal','freeo'):
            key=title+'/'+kind
            exceptions=upper(rows,A.pop(key)['picks'],kind)
            rec=dict(upper=exceptions)
            if kind=='rekey':
                rec.update(colourproof(rows,len(rows)-exceptions))
                rec['lower']=exceptions
            elif key in B:
                lb,nbr=lower(rows,B.pop(key),kind=='freeo')
                assert lb==exceptions,(key,lb,exceptions)
                rec.update(lower=lb,leaves=nbr)
            else:rec['lower']=None
            stats[kind]=rec
        assert stats['literal_incompatible']>=stats['rekey']['upper']>=stats['literal']['upper']>=stats['freeo']['upper']
        print(title,stats['n'],stats['literal_incompatible'],stats['rekey']['upper'],stats['literal']['upper'],stats['freeo']['lower'],stats['freeo']['upper'],flush=True)
        out[title]=stats
    assert not B and not A
    export(out,'optima.json')
if __name__=='__main__':main()

"""An additional transparent certificate for the slot-preserving alternative."""
from iv38 import *
from checks38 import ad
from collections import defaultdict
def example():
    inp=dispatch('ZL','IVraw')
    d=defaultdict(list)
    for k,q in inp.items():
        for j,w in enumerate(q):
            if w.startswith('qok'):d[w].append((k,q,j,w))
    rows=sum(d.values(),[])
    keys=['token_n']+ad;allterms=set(d)
    target=getgoal();full=score38(rows,allterms)
    n=len(d)-target['type_n']
    costs={}
    for w in allterms-required:
        a=score38(d[w],{w})
        costs[w]=[a[k]for k in keys]
    need=[full[k]-target[k]for k in keys]
    memo=[]
    def visit(opts,left,total,loss):
        if left==0:
            if not any(total):
                seen=score38(rows,allterms-set(loss))
                memo.append(dict(omitted=sorted(loss),diff={k:[seen[k],target[k]]for k in seen if seen[k]!=target[k]}))
            return
        # The largest total across this many candidate types is an upper bound.
        if total[0]<left:return
        cand=[w for w in opts if all(t>=m for t,m in zip(total,costs[w]))]
        if len(cand)<left:return
        for k,b in enumerate(total):
            if b>sum(sorted((costs[w][k]for w in cand),reverse=True)[:left]):return
        for i,w in enumerate(cand):
            if len(cand)-i<left:break
            if total[0]>sum(costs[x][0]for x in cand[i:i+left]):break
            visit(cand[i+1:],left-1,[t-m for t,m in zip(total,costs[w])],loss+[w])
    visit(sorted(costs,key=lambda w:(-costs[w][0],w)),n,need,[])
    assert len(memo)==2 and all(r['diff']for r in memo)
    return memo
if __name__=='__main__':print(json.dumps(example(),indent=1))

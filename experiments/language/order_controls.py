"""Does local paragraph alignment provide evidence of label reading order?
Shuffle label order ONLY, keeping actual assigned paragraph, label strings and number fixed.
And compare with assignment to non-matching paragraphs after controlling for row sizes.
"""
from local_rows import *
from itertools import permutations
def many(A,P):
    # DP evaluating all specified permutations against one paragraph.
    if A.shape[0]==1:return np.full(len(P),A.max())
    d=A[P[:,0]].copy()
    for j in range(1,P.shape[1]):
        c=A[P[:,j]].copy()
        c[:,1:]+=np.maximum.accumulate(d[:,:-1],axis=1)
        c[:,0]=-np.inf;d=c
    return d.max(1)/P.shape[1]
def test(t='ZL3b-n',ns=9999):
    rng=np.random.default_rng(408152)
    rows=row_data(t);n=len(rows)
    v=np.zeros((n,n,4));sim=np.zeros((ns,n,3));obs=np.zeros((n,3))
    notes=[]
    for i,(p,ri,ls,ws,q,txt) in enumerate(rows):
        L=[w for j,r,w in ls if r=='Lf' and w];m=len(L)
        if m<=7:
            idx=np.array(list(permutations(range(m))))
            pick=rng.integers(len(idx),size=ns)
        else:
            idx=np.argsort(rng.random((ns,m)),axis=1)
            pick=np.arange(ns)
        for j,(p2,ri2,_,W,_,_) in enumerate(rows):
            if p2!=p:continue
            M=np.array([[ed(pack(u),pack(w)) for w in W] for u in L])
            f=ordered(M);r=ordered(M[::-1])
            order=many(M,idx);o=order.mean()
            v[i,j]=[o,f-o,r-o,f-r]
            if j==i:
                back=many(M,idx[:,::-1])
                obs[i]=[f,r,f-r]
                sim[:,i,0]=order[pick];sim[:,i,1]=back[pick];sim[:,i,2]=order[pick]-back[pick]
                notes.append([p,ri,m,len(W),round(f,6),round(r,6),round(o,6)])
    result={}
    for q in ('O','S','all','robust'):
        ids=[]
        for i,(p,ri,ls,ws,k,txt) in enumerate(rows):
            if q=='robust' and (p in ('f88r','f89r2') or txt[0]<ls[0][0] or (p=='f99v' and ri==4)):continue
            if k==q or q in ('all','robust'):ids.append(i)
        a=obs[ids].sum(axis=0);b=sim[:,ids].sum(axis=1)
        ordered_test=stats(a,b,['forward','reverse','forward_minus_reverse'])
        assignment=permute(v[ids][:,ids,:],[rows[x][0] for x in ids],['random_order','forward_net','reverse_net','forward_minus_reverse'],seed=408016,nsim=19999)
        result[q]={'rows':len(ids),'order_with_paragraph_fixed':ordered_test,'paragraph_alignment':assignment}
        print(t,q,[(r['z'],r['p_maxT']) for r in ordered_test.values()],[(r['z'],r['p_maxT']) for r in assignment.values()])
    with open(ROOT/(t+'-order.csv'),'w',encoding='utf-8-sig') as f:
        c=csv.writer(f);c.writerow(['panel','group','labels','paragraph_words','forward','reverse','random_expected']);c.writerows(notes)
    json.dump(result,open(ROOT/(t+'-order.json'),'w'),indent=2,default=float)
if __name__=='__main__':
    for t in DIGEST:test(t)

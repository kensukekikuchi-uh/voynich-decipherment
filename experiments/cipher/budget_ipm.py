"""Key-free relaxation. Finite code forms arbitrary, constrained only by table size.
LP is a superset of every exact single/paired-chunk, globally fixed dictionary.
Use a rational feasible dual, not floating-point optimizer residuals as evidence.
"""
from cipher import *
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
def bound(rows,cap=(138,138,138),tag='ZL',storedual=False):
    # Maximize count of observed words covered. z[w] <= u[w]+ sum min(p[q], s[y]); code counts by role <= capacity.
    # Eliminating the y vars: for any partition of each word's split points into a subset of prefix
    # cover costs and the complementary suffix cover costs, z[w] <= u[w] + sum chosen terms.
    # Use full sparse program with -min f and exact dual check.
    cnt=C.Counter(w for _,_,_,ws in rows for w in ws if w!='?')
    words=sorted(cnt);m=len(words)
    # Simpler valid upper bound by dual: split each word's weight between each matching prefix and suffix
    # inventory. Prefix weight p_ij on split ij and suffix credit = w_i - p_ij. For every possible
    # dictionary of <=B each, total covered count <= sum residual + largest B credits in each inventory.
    # Learn per-token cap v_i (0..freq) credited to each of all the possible cover options.
    plist=sorted(set(w[:i] for w in words for i in range(1,len(w))))
    slist=sorted(set(w[i:] for w in words for i in range(1,len(w))))
    px={w:i for i,w in enumerate(plist)};sx={w:i for i,w in enumerate(slist)}
    edges=[(j,px[w[:i]],sx[w[i:]]) for j,w in enumerate(words) for i in range(1,len(w))]
    # Variables: v_i; f_edge (credit to P); threshold U,P,S; excess zU,zP,zS
    n0=m+len(edges);u0=n0+3;p0=u0+m;s0=p0+len(plist);n=s0+len(slist)
    c=np.zeros(n);c[:m]=-1;c[n0:u0]=cap;c[u0:]=1
    bounds=[(0,cnt[w])for w in words]+[(0,None)]*(n-m)
    aa=[];bb=[];values=[]
    def add(a,b,v):aa.append(a);bb.append(b);values.append(v)
    m1=m+len(plist);m2=m1+len(slist)
    for j,w in enumerate(words):
        add(j,j,1);add(j,n0,-1);add(j,u0+j,-1)
    for k in range(len(plist)):
        add(m+k,n0+1,-1);add(m+k,p0+k,-1)
    for k in range(len(slist)):
        add(m1+k,n0+2,-1);add(m1+k,s0+k,-1)
    for ei,(j,p,s) in enumerate(edges):
        add(m+p,m+ei,1);add(m1+s,j,1);add(m1+s,m+ei,-1)
        add(m2+ei,m+ei,1);add(m2+ei,j,-1)
    M=coo_matrix((values,(aa,bb)),shape=(m2+len(edges),n)).tocsr()
    rr=linprog(c,A_ub=M,b_ub=np.zeros(M.shape[0]),bounds=bounds,method='highs-ipm',options={'time_limit':180,'ipm_optimality_tolerance':1e-6,'threads':1})
    if not rr.success:raise RuntimeError(rr.message)
    # Clamp & round to integers, then recompute a rigorous inequality using no numerical tolerance.
    scale=10**6
    credits=[min(cnt[w]*scale,max(0,round(float(x)*scale))) for w,x in zip(words,rr.x[:m])]
    pcred=[0]*len(plist);scred=[0]*len(slist); ec=[]
    for ei,(j,p,s) in enumerate(edges):
        money=max(0,min(credits[j],round(float(rr.x[m+ei])*scale)))
        pcred[p]+=money;scred[s]+=credits[j]-money;ec.append(money)
    top=[sum(sorted(x,reverse=True)[:b])for x,b in zip([credits,pcred,scred],cap)]
    # Every covered word incurs either u[w] or at least one p+q sum, so this double-count upper bound is rigorous.
    N=sum(cnt.values());unfunded=(sum(credits)-sum(top)+scale-1)//scale
    result={'tag':tag,'capacities':list(cap),'tokens':N,'types':m,'unrepresentable_at_least':unfunded,
            'basis_points':int(10000*unfunded/N),'simple_cardinality_bound':max(0,m-cap[0]-cap[1]*cap[2]),
            'integer_scale':scale,'sum_credits':sum(credits),'upper_covered_credit':sum(top),'credits_by_role':top}
    if storedual:write('witness_ipm_'+tag+'.json',{'summary':result,'credits':credits,'edge_credit':ec})
    return result
if __name__=='__main__':
    r={}
    for source_name,mode in [('ZL','strict'),('IT','strict'),('RF','strict'),('ZL','joined'),('ZL','split')]:
        rows=list(read(source_name,mode))
        for caps in [(138,138,138),(138,108,30),(138,30,108)] if source_name=='ZL' and mode=='strict' else [(138,138,138)]:
            key=source_name+'_'+mode+'_'+'_'.join(str(i) for i in caps)
            r[key]=bound(rows,caps,key,source_name=='ZL' and mode=='strict')
            print(r[key],flush=True)
            write('budget_ipm.json',r)
    for l in ('la','it'):
        rows=list(read());a,b,c,reveal,n,m=controls(rows,l,10214 if l=='la' else 97562)
        for k,rr in [('clean',a),('drop3',c)]:
            key=l+'_'+k
            r[key]=bound(rr,tag=key)
            assert r[key]['unrepresentable_at_least']<=m-len([w for _,_,_,ws in rr for w in ws])
            print(r[key],flush=True)
            write('budget_ipm.json',r)


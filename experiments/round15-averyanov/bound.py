"""LP suggests compact integer counting certificates. Solver feasibility is never a proof."""
from recover import grids,target_lists,listed,TRAIN,TEST,SIGNS,export,generate,encode,join
from collections import defaultdict
from itertools import product
from math import gcd
from functools import reduce
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from pathlib import Path
import json
from random import Random

def choices(w,free):
    a=(w,w[1:])if free and w.startswith('o')else(w,)
    return sorted(set((v[:j],v[j:])for v in a for j in range(1,len(v))))
def lp(rows,free,K=6):
    atoms=[choices(r[-1],free)for r in rows]
    n=len(rows)
    if n==0:return dict(Q=1,n=0,charges=[])
    # variables b_i, followed by each cut allocation x_ip, followed by cell-capacities g_c
    # 0<=x_ip<=b_i; for prefix type sum x <= g[c]; for suffix type sum b-x <= g[c]
    l={};types=defaultdict(list);caps=set()
    for i,((s,j,a,w),u) in enumerate(zip(rows,atoms)):
        for h,(p,q)in enumerate(u):
            l[i,h]=x=n+len(l)
            types[(0,a[0],p)].append((x,1));types[(1,a[1],q)].extend([(i,1),(x,-1)])
            caps.update([(0,a[0]),(1,a[1])])
    g={(r,a):n+len(l)+i for i,(r,a)in enumerate(sorted(caps))}
    A=[[(x,1),(i,-1)]for(i,h),x in l.items()]
    A+= [u+[(g[r,a],-1)]for (r,a,p),u in sorted(types.items())]
    if A:
        r,c,x=zip(*((i,j,k)for i,u in enumerate(A)for j,k in u))
        B=coo_matrix((x,(r,c)),shape=(len(A),n+len(l)+len(g))).tocsr()
        loss=linprog([-1]*n+[0]*len(l)+[K]*len(g),A_ub=B,b_ub=np.zeros(len(A)),bounds=[(0,1)]*n+[(0,None)]*(len(g)+len(l)),method='highs')
        assert loss.success,loss.message
        val=loss.x
    else:val=np.ones(n)
    # Convert to an EXACT feasible integral certificate. A few candidate scales avoid
    # weakened rounding on e.g. exact thirds. No reported lower bound uses loss.fun.
    def form(Q):
        z=[];acc=defaultdict(int)
        for i,(s,j,a,w) in enumerate(rows):
            b=max(0,min(Q,int(round(Q*val[i]))))
            if not b:continue
            u=[]
            for h,(p,q) in enumerate(atoms[i]):
                x=max(0,min(b,int(round(Q*val[l[i,h]]))))
                u.append(x);acc[(0,a[0],p)]+=x;acc[(1,a[1],q)]+=b-x
            z.append([s,j+1,b,u])
        m=defaultdict(int)
        for (r,a,p),x in acc.items():m[r,a]=max(m[r,a],x)
        return dict(Q=Q,n=n,charges=z),sum(r[2]for r in z)-K*sum(m.values()),sum(m.values())
    def key(t):
        D=t[0]['Q']; b=t[1];alpha=t[2]
        return ((b+D-1)//D,b/D,-D)
    obj,slack,alpha=max((form(D)for D in (1,2,3,6,12,60,2520,720720,10**8)),key=key)
    Q=obj['Q'];gcd0=reduce(gcd,(t for s,j,b,u in obj['charges']for t in [b,*u]),Q)
    if gcd0>1:
        obj.update(Q=Q//gcd0,charges=[[s,j,b//gcd0,[x//gcd0 for x in u]]for s,j,b,u in obj['charges']])
        alpha//=gcd0;slack//=gcd0
    return obj
def simple(rows):
    # One terminal in each witnessed role. Free stripping of a first o cannot affect this.
    seen=defaultdict(dict)
    for s,j,a,w in rows:
        seen[a[1]].setdefault(w[-1],(s,j+1,a,w))
    return {a:list(d.values())for a,d in sorted(seen.items())if len(d)>6}
def controls(gold,idx):
    anchor=encode(gold,260000+1000*idx,0);line=join(anchor)
    witnesses=defaultdict(set)
    for s,j,a,w in listed(line,gold,SIGNS):
        p,q=anchor[s][j]
        assert p and q and p+q==w
        witnesses[0,a[0]].add(p);witnesses[1,a[1]].add(q)
    assert max(map(len,witnesses.values()))<=6
    return line
def jobs():
    answers=target_lists()[0];arms,_,_=grids()
    for idx,(title,gold)in enumerate(answers.items()):
        for arm,seq in arms.items():
            for part,sgns in [('train',TRAIN),('test',TEST),('full',SIGNS),('leaf',TEST[-2:])]:
                yield title+'/'+arm+'/'+part,listed(seq,gold,sgns)
        yield title+'/planted/full',listed(controls(gold,idx),gold,SIGNS)
def main():
    packets={};witness={}
    for name,rows in jobs():
        tails=simple(rows)
        if tails:witness[name]=tails
        for free in (False,True):
            packets[name+('/freeo'if free else'/literal')]=lp(rows,free)
    Path('charges.json').write_text(json.dumps(packets,ensure_ascii=False,separators=(',',':'))+'\n')
    export(witness,'terminals.json')
if __name__=='__main__':main()

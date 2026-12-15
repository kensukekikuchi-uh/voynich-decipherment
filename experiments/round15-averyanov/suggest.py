"""Dual certificate for exhaustive post-analysis minimum-exception estimates.
Only this search uses scipy; proof.py is integer only.
"""
import json,math
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from collections import defaultdict
from pathlib import Path
from audit import cuts,grouped

def search(rows,free,goal,K=6,maxdepth=24,strong=False):
    n=len(rows);allopts=[cuts(w,free)for s,j,a,w in rows]
    # literal role, observed plaintext letter, possible chunk retained in that role
    records=[[(('L'+a[0],p),('R'+a[1],q))for p,q in opts]for (*_,a,w),opts in zip(rows,allopts)]
    if not goal:return []
    visited=[0]
    def recurse(on,off,depth,probe=False):
        visited[0]+=int(not probe)
        if depth>maxdepth or visited[0]>512:raise ArithmeticError('branch budget')
        budget=defaultdict(lambda:K)
        for c,v in on:budget[c]-=1
        assert min(budget.values(),default=K)>=0
        permitted=lambda t: t in on or t not in off and budget[t[0]]>0
        where={};types=defaultdict(list);ineq=[]
        for i,rec in enumerate(records):
            for left,right in rec:
                if not(permitted(left)and permitted(right)):continue
                xy=[]
                for t in (left,right):
                    if (i,t)not in where:
                        k=where[i,t]=n+len(where);types[t].append(k)
                    xy.append(where[i,t])
                ineq.append([(i,1),(xy[0],-1),(xy[1],-1)])
        start=n+len(where)
        C=[-1]*n+[0]*len(where);gamma={};branch={}
        for t,key in sorted(types.items()):
            if t in on:
                for k in key:C[k]=1
            else:
                c=t[0]
                if c not in gamma:gamma[c]=len(C);C.append(budget[c])
                branch[t]=len(ineq)
                ineq.append([(k,1)for k in key]+[(gamma[c],-1)])
        if not ineq:
            if probe:return n
            assert n>=goal
            return [1,[1]*n,[]]
        r,x,v=zip(*((i,j,p)for i,u in enumerate(ineq)for j,p in u))
        A=coo_matrix((v,(r,x)),shape=(len(ineq),len(C))).tocsr()
        obj=linprog(C,A_ub=A,b_ub=np.zeros(len(ineq)),bounds=[(0,1)]*n+[(0,None)]*(len(C)-n),method='highs')
        assert obj.success
        if probe:return -obj.fun
        rates=obj.x
        # Exact ceiling. On all cuts set B equal to the minimum of X+Y, capped at Q.
        def cert(Q):
            cost=0;high=defaultdict(int);X={}
            for t,u in types.items():
                z=0
                for k in u:
                    z+=max(0,min(Q,round(float(rates[k])*Q)))
                if t in on:cost+=z
                else:high[t[0]]=max(high[t[0]],z)
            for c,z in high.items():cost+=budget[c]*z
            for (i,t),k in where.items():
                value=max(0,min(Q,round(float(rates[k])*Q)))
                if value:X[i,t]=value
            B=[Q]*n
            for i,rec in enumerate(records):
                for a,b in rec:
                    if permitted(a) and permitted(b):
                        B[i]=min(B[i],X.get((i,a),0)+X.get((i,b),0))
            val=(sum(B)-cost+Q-1)//Q
            if val>=goal:return [Q,B,[[i,*t,b]for (i,t),b in sorted(X.items())]]
        for Q in [1,2,3,4,6,12,60,2520,10**7]:
            ret=cert(Q)
            if ret is not None:return ret
        shadow=obj.ineqlin.marginals
        # If no integral certificate yet, partition by a fractional spelling activation.
        useful=[t for t,i in branch.items()if -1+1e-7<shadow[i]<-1e-7]
        if not useful:raise ArithmeticError(('integer optimum mismatch',goal,-obj.fun,depth))
        t=min(useful,key=lambda t:(abs(.5+shadow[branch[t]]),-len(types[t]),t))
        if strong and free and n>160 and len(useful)>2:
            candidates=sorted(useful,key=lambda u:(-len(types[u])*abs(shadow[branch[u]]*(1+shadow[branch[u]])),u))[:12]
            def effect(u):
                a=recurse(on|{u},off,depth+1,True)
                b=recurse(on,off|{u},depth+1,True)
                x,y=sorted([min(d,goal+.01)+obj.fun for d in (a,b)])
                return (int(min(a,b)>goal-1+1e-7),.82*x+.18*y)
            t=max(candidates,key=effect)
            print('split',visited[0],depth,t,round(-obj.fun,4),flush=True)
        return dict(atom=t,on=recurse(on|{t},off,depth+1),off=recurse(on,off|{t},depth+1))
    u=recurse(set(),set(),0)
    if visited[0]>1:print('nodes',visited[0],flush=True)
    return u
if __name__=='__main__':
    fits=json.loads(Path('achieved.json').read_text());allc={};hard={}
    for name,rows in grouped():
        if '/planted/'in name or '/raw/' in name:continue
        for kind in ('literal','freeo'):
            key=name+'/'+kind
            strong=key in ('Vic/first/full/freeo','Vic/single/full/freeo')
            goal=len(rows)-len(fits[key]['picks'])
            cert=search(rows,kind=='freeo',goal,strong=strong)
            print(key,goal,'proposed',flush=True)
            (hard if strong else allc)[key]=cert
    for key,obj in [('lower',allc),('extra',hard)]:
        Path(key+'.json').write_text(json.dumps(obj,separators=(',',':'))+'\n')


"""Independent minimum-exception stress test: all-cuts sharing, not trained decoding."""
from audit import cuts,grouped
from collections import defaultdict
from itertools import product
from scipy.sparse import coo_matrix
from scipy.optimize import milp,LinearConstraint
from grid import export
from recover import cells
import numpy as np,json
from pathlib import Path
def best(rows,kind,limit=12):
    # group each binary x by (attested row, role, spelling). Unlike the relaxed dual
    # counting bound a slot uses exactly one of its permissible cuts when it counts.
    modes={'freeo','literal','rekey'}
    assert kind in modes
    mask=kind=='rekey';alts=[];cell={};ins=defaultdict(list);active=defaultdict(list)
    for i,(s,j,a,w)in enumerate(rows):
        options=sorted(cells(w))if mask else cuts(w,kind=='freeo')
        for u in options:
            v=len(alts);alts.append((i,u));active[i].append(v)
            for r,letter in enumerate(a):
                item=(r,letter,u[r]);k=cell.setdefault(item,len(cell))
                ins[i,k].append(v)
    n=len(alts);m=len(cell)
    if not n:return dict(status=0,score=0,gap=0,picks=[])
    pairs=defaultdict(list)
    for (r,letter,p),k in cell.items():
        pairs[r,letter].append(k+n)
        if mask:pairs[r,'#'+p].append(k+n)
    constraints=[]
    def add(items,limit):
        constraints.append((items,limit))
    for z in active.values():add([(h,1)for h in z],1)
    for (i,k),v in ins.items():add([(h,1)for h in v]+[(k+n,-1)],0)
    for v in pairs.values():add([(h,1)for h in v],1 if mask else 6)
    r,c,x=zip(*((i,j,v)for i,(a,_)in enumerate(constraints)for j,v in a))
    A=coo_matrix((x,(r,c)),shape=(len(constraints),n+m)).tocsc()
    result=milp([-1.]*n+[0.]*m,integrality=np.ones(n+m),bounds=(0.,1.),
        constraints=LinearConstraint(A,-np.inf,[t for _,t in constraints]),
        options=dict(time_limit=limit,mip_rel_gap=0.))
    assert result.x is not None,result.message
    chosen=[(rows[i][0],rows[i][1]+1,u[0],u[1])for h,(i,u)in enumerate(alts)if result.x[h]>.5]
    return dict(status=int(result.status),score=len(chosen),gap=int(np.floor(-result.mip_dual_bound+1e-5))-len(chosen),picks=chosen)
if __name__=='__main__':
    lower=json.loads(Path('bounds.json').read_text());res={}
    for name,rows in grouped():
        if '/planted/'in name or '/raw/' in name:continue
        for kind in ('literal','freeo','rekey'):
            key=name+'/'+kind;lb=lower.get(key,{}).get('lower')
            r=best(rows,kind,15)
            err=len(rows)-r['score']
            if lb is not None:assert lb<=err
            print(key,lb,err,r['status'],r['gap'],flush=True)
            res[key]=r
            export(res,'achieved.json')

from collections import defaultdict
from hashlib import sha256
import csv
from pathlib import Path
import sys
import numpy as np
from scipy.optimize import Bounds,LinearConstraint,milp
from scipy.sparse import lil_matrix

p=Path(sys.argv[1]); assert sha256(p.read_bytes()).hexdigest()=="e59a38f8381695c2b0d7bfca06661a497f3a486e38292defa7c699c746534ed0"
G={};F={}
for r in csv.DictReader(p.open(),delimiter='\t'):
 ({'GROUP':G,'FACE':F}[r['TYPE']])[r['ID']]=tuple(r['ITEMS'].split())
assert (len(G),len(F))==(16,120)
GV={g:i for i,g in enumerate(G)}
GW={(g,w):i+len(GV) for i,(g,w) in enumerate((g,w) for g in G for w in G[g])}
FX={f:i+len(GV)+len(GW) for i,f in enumerate(F)}
W={w for g,w in GW}
series=[]
def add(pairs,lo=-np.inf,hi=np.inf):series.append((dict(pairs),lo,hi))
add(((i,1) for i in GV.values()),14,14)
for g in ('01','07','L12','R04'):add(((GV[g],1),),1,1)
for j in range(1,14): add(((GV[g],1) for g in G if int(g[-2:])==j),1)
for g, ws in G.items():add([(GV[g],-1)]+[(GW[g,w],1) for w in ws],0,0)
for w in W:
 k=[j for (g,u),j in GW.items() if u==w]
 add(((j,1) for j in k),hi=1)
 add([(i,1) for f,i in FX.items() if w in F[f]]+[(i,-4) for i in k],0)
add(((j,1) for (g,w),j in GW.items() if w in F['f9v']),1)
add(((FX['f9v'],1),),1,1)
leaves=defaultdict(list)
for f in F:leaves[f[:-1]].append(FX[f])
for isl in leaves.values():
 if len(isl)>1:add(((i,1) for i in isl),hi=1)

def solve(cap=None):
 q=list(series)
 if cap is not None:q.append(({x:1 for x in FX.values()},-np.inf,cap))
 k=len(GV)+len(GW)+len(FX)
 A=lil_matrix((len(q),k))
 z=np.zeros(k)
 for j in FX.values():z[j]=1
 for i,(pairs,b,c) in enumerate(q):
  for j,v in pairs.items():A[i,j]=v
 R=milp(z,integrality=np.ones(k),bounds=Bounds(0,1),constraints=LinearConstraint(A.tocsr(),[x[1] for x in q],[x[2] for x in q]),options={'time_limit':75,'mip_rel_gap':0})
 print('status primal dual gap',R.status,R.fun,getattr(R,'mip_dual_bound',None),getattr(R,'mip_gap',None),flush=True)
 if R.x is None:return R,None
 a=[f for f,x in FX.items() if R.x[x]>.5]
 ww={g:w for (g,w),i in GW.items() if R.x[i]>.5}
 assert len(ww)==len(set(ww.values()))==14 and set(ww)>={'01','07','L12','R04'}
 assert {int(g[-2:]) for g in ww}==set(range(1,14))
 assert 'f9v' in a and any(w in F['f9v'] for w in ww.values()) and len(a)==len(set(x[:-1] for x in a))
 C={w:sum(w in F[f] for f in a) for w in ww.values()};assert min(C.values())>=4
 print('faces',len(a),' '.join(a),'groups',' '.join(f'{g}={w}:{C[w]}' for g,w in ww.items()),flush=True)
 return R,a
r,a=solve()
if a is not None: solve(cap=len(a)-1)

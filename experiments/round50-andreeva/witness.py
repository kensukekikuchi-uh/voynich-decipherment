"""Constructive witnesses via binary optimization; integer check doesn't trust optimizer status."""
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from core import *
def optimize(inc,n,d):
 F=sorted(inc);K=classes(n)
 M=np.array([[int(k in {cls(x,n)for x in inc[f]})for f in F]for k in K])
 if (M.sum(1)>=4).sum()<d:
  return {'deficient':{k:int(v) for k,v in zip(K,M.sum(1))if v<4}}
 # all class indicators optional; no advantage in setting more than d.
 u=len(F);z=len(K)
 A=np.concatenate((M,-4*np.eye(z)),axis=1)
 cons=[LinearConstraint(A,np.zeros(z),np.inf),LinearConstraint(np.r_[np.zeros(u),np.ones(z)],d,d)]
 goal=np.r_[np.ones(u),np.zeros(z)]
 sol=milp(goal,constraints=cons,bounds=Bounds(0,1),integrality=1,options={'time_limit':10,'mip_rel_gap':0.02})
 if sol.x is None:return {'pending':True}
 picked=[F[i]for i in np.flatnonzero(sol.x[:u]>.5)]
 evidence={k:[f for f in picked if k in {cls(x,n)for x in inc[f]}] for k in K}
 assert len(set(picked))==len(picked)
 eligible=sorted(k for k,v in evidence.items()if len(v)>=4)
 assert len(eligible)>=d
 return {'witness_size':len(picked),'pages':picked,'eligible':eligible,'counts':[len(evidence[k])for k in K]}
def main():
 all_inc=get('incidence.json');q={}
 for k,v in all_inc.items():
  q[k]={}
  for size,need in [(13,13),(16,14)]:
   answer=optimize(v,size,need);q[k][str(size)]=answer
   print(k,size,answer.get('witness_size','?'),flush=True)
 save('witnesses.json',q)
if __name__=='__main__':main()

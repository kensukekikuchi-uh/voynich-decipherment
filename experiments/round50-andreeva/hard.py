"""Construct a *feasibility* witness only. A selected word below is not a translation."""
from core import *
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import lil_matrix
def freeze():
 bank={};raw={}
 for e,p in FILES.items():
  faces=read(p,'HerbP');d={}
  for f,r in faces.items():
   d[f]=defaultdict(list)
   for line,s in r:
    for token in re.split(r'[.\s|]+',s):
     if re.fullmatch('[a-z]+',token):d[f][token].append(line)
  raw[e]=d
 common={f:set.intersection(*(set(raw[edit][f])for edit in FILES))for f in faces}
 return common,raw
def solve(common,raw):
 F=sorted(common);forms=set()
 for k,words in CHART.items():
  for w in words:
   if '.' not in w and sum(w in v for v in common.values())>=4:forms.add((cls(k,16),w))
 L=sorted(forms)
 # Binary variables: face, selected class-word pair
 n=len(F)+len(L);A=[];lo=[];hi=[]
 def con(a,x,b):
  r=np.zeros(n)
  for i,v in x:r[i]+=v
  A.append(r);lo.append(a);hi.append(b)
 def fvars(pred):return [(i,1)for i,f in enumerate(F) if pred(f)]
 def lvars(pred):return [(len(F)+i,1) for i,(k,w) in enumerate(L)if pred(k,w)]
 con(14,lvars(lambda k,w:True),14)
 con(1,lvars(lambda k,w:w in common['f9v']),np.inf)
 con(1,fvars(lambda f:f=='f9v'),1)
 for leaf in sorted(set(f[:-1]for f in F)):
  con(0,fvars(lambda f:f[:-1]==leaf),1)
 for k in classes(16):
  con(int(k in ('L12','R04','07','01')),lvars(lambda r,w:k==r),1)
 for b in classes(13):
  con(1,lvars(lambda r,w:r.endswith(b)),np.inf)
 for word in sorted(set(w for k,w in L)):
  con(0,lvars(lambda r,w:w==word),1)
 for j,(k,w)in enumerate(L):
  con(0,fvars(lambda f:w in common[f])+[(len(F)+j,-4)],np.inf)
 sol=milp(np.r_[np.ones(len(F)),np.zeros(len(L))],integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(np.array(A),lo,hi),options={'time_limit':45,'mip_rel_gap':0.1})
 if sol.x is None:
  print('No positive certificate from search, status',sol.message)
  return
 ids=np.flatnonzero(sol.x>.5)
 pick=[F[i]for i in ids if i<len(F)]
 role={k:w for k,w in (L[i-len(F)]for i in ids if i>=len(F))}
 hits={k:{f:{e:raw[e][f][w][0]for e in FILES}for f in pick if w in common[f]}for k,w in role.items()}
 # Keep one deterministic piece of evidence per supported word, face, and edition.
 out={'faces':pick,'symbols':role,'lines':hits}
 print(len(pick),'faces',pick,'classes',len(role),'minimum',min(map(len,hits.values())))
 save('hard-witness.json',out)
if __name__=='__main__':solve(*freeze())

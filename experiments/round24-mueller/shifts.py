"""Descriptive length-preserving shifts, and a second exact all-six solver."""
from core import *
from worddata import *
from pathlib import Path
def fast(L):
 assert tuple(t for t,A in L)==T
 q,a,l,i,g,b=[{frozenset(s)for s in opt}for _,opt in L]
 assert len(q)==1
 Q=next(iter(q))
 A=[x for x in a if len(Q&x)==3];G=[x for x in g if len(Q&x)==3]
 for W in l:
  f=Q&W
  if len(f)!=1:continue
  for U in Q-f:
   Y=W|{U}
   if Y not in i:continue
   for C in A:
    if U in C or not f<=C or len(W&C)!=3:continue
    # f=A, U=I, W-C=L and (W&C)-f={O,T}. GAMBE intersects ACETO in A,E
    # and ALITO only in A. Hence (GAMBE & Q)-f={B,E}.
    for Z in G:
     if Z&Y!=f or len(Z&C)!=2:continue
     base=((Z&Q)-f)|(W-C)|{U}
     for O in (W&C)-f:
      F=base|{O}
      if F in b:yield tuple(map(sig,(Q,C,W,Y,Z,F)))
def shift(ed):
 H=all_words(ed,'split',False);pool=H['all']
 by_length={n:[s for k,j,s in pool if len(s)==n]for n in (4,5)}
 A={'f104r':{'f104r'},'f78r':{'f78r'},'bath':set(Q)}
 slots={g:{n:[i for i,(k,j,s)in enumerate(x for x in pool if len(x[2])==n)if k.split('.')[0]in fs]for n in (4,5)}for g,fs in A.items()}
 X=repeat(criteria(H,'bath'))
 def shifted(g,n,j):
  W=by_length[n];m=len(W);offset=m*j//200
  values=[W[(i+offset)%m]for i in slots[g][n]]
  return {sig(s)for s in values if unique(s)}
 results={}
 for group in ['f78r','bath']:
  # Selection before the shift, not an outcome-normalized sample.
  R=[]
  for j in range(200):
   a=shifted('f104r',5,j);f=shifted(group,4,j);v=shifted(group,5,j)
   D=[X[0],(T[1],a),(T[2],f),(T[3],v),(T[4],v),X[5]]
   hits=set(fast(D))
   if j in [0,1,47,99,123,199]:
    assert hits==set(z for z,_ in injection(D))
   if j==0:
    assert hits==set(z for z,_ in injection(repeat(criteria(H,group))))
   R.append(len(hits))
  results[group]=dict(observed=R[0],nonzero=sum(v>0 for v in R[1:]),gte=sum(v>=R[0]for v in R[1:]),shifts=R[1:])
 return {'token_totals':{n:len(W)for n,W in by_length.items()},'slots':{g:{n:len(u)for n,u in d.items()}for g,d in slots.items()},'counts':results}
if __name__=='__main__':print(json.dumps({ed:shift(ed)for ed in iv.files},indent=1))

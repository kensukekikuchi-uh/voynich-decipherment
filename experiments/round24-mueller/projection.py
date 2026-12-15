"""Projected preimage support of ALITO and LATO without either pool in fit."""
from collections import Counter
from worddata import *
def project(ed):
 H=all_words(ed,'split',False)
 L=repeat(criteria(H,'bath'))
 A=[L[i]for i in (0,1,4,5)]
 assert set('LATOALITO')<=set(''.join(t for t,_ in A))
 outcomes=Counter();miss=Counter();tot=0
 rawkeys=[]
 for X,Y in injection(A):
  for inv in solutions(X,Y):
   tot+=1
   out={v:k for k,v in inv.items()}
   l,i=[sig(make_word(w,out))for w in ('LATO','ALITO')]
   outcomes[l,i]+=1
   miss[int(l in L[2][1])+int(i in L[3][1])*2]+=1
   if l in L[2][1]and i in L[3][1]:rawkeys.append((X[0],X[1],l,i,X[2],X[3],tuple(sorted(inv.items()))))
 valid={(x,y)for x,y in outcomes if x in L[2][1]and y in L[3][1]}
 tuples=set(X for X,Y in injection(L))
 assert tot==counts(A)['keys']and len(rawkeys)==len(tuples)*2 and set(z[:6]for z in rawkeys)==tuples
 assert {(X[2],X[3])for X in tuples}==valid
 def states(x):
  s={i for i in range(len(x))if len({t[i]for t in x})==1}
  return sorted(s)
 return dict(four_constraints_tuples=counts(A)['tuples'],four_constraints_keys=tot,
  unique_pairs=len(outcomes),unique_lato=len({v[0]for v in outcomes}),unique_alito=len({v[1]for v in outcomes}),
  keys_by_presence={['none','lato','alito','both'][c]:miss[c]for c in range(4)},after_check_distinct_pairs=len(valid),
  counts=[[a,b,n,int((a,b)in valid)]for (a,b),n in sorted(outcomes.items())],fitted_tuples=sorted(tuples))
if __name__=='__main__':
 out={ed:project(ed)for ed in iv.files}
 out['all_common']=sorted(set.intersection(*(set(v['fitted_tuples'])for v in out.values())))
 print(json.dumps(out,indent=1))

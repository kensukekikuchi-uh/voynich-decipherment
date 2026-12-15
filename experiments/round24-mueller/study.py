"""Reported scope matrix: exact injective counts and relaxed existence."""
import sys,math,itertools,json,os
from core import *
from worddata import *
from shifts import fast
def assignment(L,inv):
 opt=L+[L[-1]]
 q,calls=feasible(opt,invert=inv)
 if q is None:return {'visited':calls,'feasible':False}
 validate(opt,q,inv)
 X,key=q;loc=[]
 for j,((t,g),bag)in enumerate(zip(opt,X)):
  k,i,v=next((u for u in g[bag]if not loc or u[:2]!=tuple(loc[-1][:2])),g[bag][0])
  loc.append([k,i,v])
 return {'visited':calls,'feasible':True,'x':X,'witness':loc,'mapping':key}
def detail(G,f,relaxed,full):
 L=criteria(G,f)
 out={'homophone_test':assignment(L,False)}
 if relaxed:
  out['free_sites_injective']=assignment(L,True)
  return out
 R=repeat(L)
 out['progress']=chain(L,full)
 full_keys=sorted(fast(R))
 assert full_keys==sorted(q for q,_ in injection(R))
 out['all_six']=full_keys
 out['preimages']={t:{s:v[s]for s in sorted({q[i]for q in full_keys})}for i,(t,v)in enumerate(R)}
 if not full_keys and full:
  out['smallest_failures']=[]
  for n in range(2,7):
   for idx in itertools.combinations(range(1,6),n-1):
    X=[R[0]]+[R[i]for i in idx]
    if next(injection(X),None)is None:
     out['smallest_failures'].append([t for t,S in X])
   if out['smallest_failures']:break
  # Certificate for nested f78r LATO + ALITO cases, before f104r independent pool.
  triad=[R[i]for i in [0,2,3]]
  out['nested_pairs']=[]
  for q,y in injection(triad):
   aceto={s:[len(set(s)&set(t))for t in q]for s in R[1][1]if len(set(s)&set(q[0]))==3}
   need=[len(set('ACETO')&set(t))for t in y]
   good=[s for s,v in aceto.items()if v==need]
   out['nested_pairs'].append(dict(bags=q,positions=[triad[j][1][q[j]]for j in (1,2)],aceto_overlaps=aceto,requirement=need,
            pair_counts_pass=good,all_signature_pass=[s for s in good if profile(q+(s,))==profile(y+('ACETO',))]))
 return out
def run(ed):
 results={'input':iv.files[ed]}
 for mode in ('split','join','envelope'):
  for coalesce in [False,True]:
   G=all_words(ed,mode,coalesce)
   k=mode+('_CS'if coalesce else '')
   d=results[k]={'scopes':metadata(G)}
   if not coalesce and mode!='envelope':d['rank']=rank(G['all'])
   for f in ('f78r','bath'):
    d[f]=detail(G,f,mode=='envelope',not coalesce and mode=='split')
 return results
if __name__=='__main__':
 print(json.dumps(dict(source=source(),results={ed:run(ed)for ed in iv.files}),indent=1))

"""Locked supplemental: event collisions and actuation of physical text targets."""
from collections import defaultdict
import audit as A,gate as G
import json, re

def compare(seq):
 groups=defaultdict(dict)
 for locus,w in seq:
  if A.recognized(w) and G.engine(w)[0] is None:
   ev=G.engine(w)[1]
   groups[ev].setdefault(w,locus)
 out=[]
 for w in G.LINE:
  _,ev,missing=G.engine(w)
  assert 'paired-carrier' not in ev
  other=[(v,k)for v,k in groups[ev].items() if v!=w]
  same=[(v,k)for v,k in other if len(v)==len(w)]
  def ex(ls):
   if not ls:return None
   v,k=ls[0]
   return dict(locus=k,**G.etrace(v))
  out.append(dict(target=w,other_types=len(other),first=ex(other),
                  same_length_types=len(same),first_equal_length=ex(same)))
 return dict(count=sum(bool(t['other_types'])for t in out),
   count_equal_length=sum(bool(t['same_length_types'])for t in out),examples=out)

def anchor(which):
 loci=A.rawlines(which)
 special={x:loci[x]for x in ['f1r.1','f76r.13','f90r1.1','f90r1.9']}
 if which=='RF':special['f85r1.10']=loci['f85r1.10']
 if which=='IT':special['f101v.22']=loci['f101v.22']
 result={};wild={}
 for w in G.MSTONE:
  scope=[(k,l)for k,l in loci.items()if A.target_locus(w,k)]
  unlimited=[];any_1=[];exact=[]
  for k,l in scope:
   vv=list(A.variants(l));xx=[z.replace('.','').replace(',','')for z in vv]
   if any('?' in r or w in r for r in xx): unlimited.append(k)
   if any(A.pattern(w).search(r)for r in xx):any_1.append(k)
   if any(w in r for r in xx):exact.append(k)
  result[w]=dict(loci=len(scope),exact_run=len(exact),wild_per_sign=len(any_1),
      arbitrary_lost_length=len(unlimited),first_unlimited=unlimited[:1])
 # Scope-insensitive wild witnesses involving no exact match.
 for w in sorted(set(G.MSTONE)|set(G.MATH)):
  pairs=[]
  for k,l in loci.items():
   for v in A.variants(l):
    x=v.replace('.','').replace(',','')
    for m in A.pattern(w).finditer(x):
     if '?'in m.group():pairs.append((k,m.group()))
  if pairs:wild[w]=pairs
 return dict(loci=special,visible=result,wild_not_exact=wild,variants_word7=sorted({A.terms(v,True)[6]for v in A.variants(loci['f1r.1'])}))
def main():
 data=A.rawlines("IT")
 left=[(k,w) for k,s in data.items() if k.startswith("f1r.") and k!='f1r.1' for w in A.terms(s,False)]
 rest=[(k,w) for k,s in data.items() if not k.startswith("f1r.") for w in A.terms(s,False)]
 assert not any(',' in s for s in data.values())
 p={v:anchor(v)for v in A.files}
 total=len(''.join(G.LINE));skipped=sum(len(G.engine(w)[2])for w in G.LINE)
 assert (total,skipped)==(43,10)
 r=dict(nchars=total,skipped=skipped,skipped_words=[w for w in G.LINE if G.engine(w)[2]],
        IT_f1r_later=compare(left),IT_other_faces=compare(rest),readings=p,
        opening_7=[G.etrace(w)for w in sorted({w for t in p.values()for w in t["variants_word7"]})])
 print(json.dumps(r,indent=2,ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main()

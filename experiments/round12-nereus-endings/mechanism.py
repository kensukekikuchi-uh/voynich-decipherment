"""Exact *separate* score extrema with frozen final 0,1,2 source marks.
The two minimum words need not be the same. Also find Pareto witnesses.
"""
from support import *
def suffix(w,b):
 return w[-b:] if b else ''
def pad_options():
 # A suffix composed of one greedy unit is applicable only to the whole word,
 # whereas any admissible two final units can be extended to length n by a
 # 'd' prefix: no longer key starts with d. Endpoints have positive emission.
 for u in UNITS:yield (u,True)
 for a,b in product(UNITS,repeat=2):
  if [s for i,s,o,st in steps(a+b,True)]==[a,b]:yield (a+b,False)
PAIRS=list(pad_options())
@lru_cache(None)
def endings(n):
 candidates=defaultdict(dict)
 for tail,whole in PAIRS:
  if len(tail)>n or (whole and len(tail)!=n):continue
  w='d'*(n-len(tail))+tail
  g=decode(w,True);score_pair=score(g)
  for b in range(3):
   tup=(b,suffix(w,b))
   candidates[tup].setdefault(score_pair,w)
 return dict(candidates)
def check():
 nwords=0;slots=0
 # Independent full enumeration, not restricted to final greedy-unit pairs.
 for n in range(1,5):
  real=defaultdict(set)
  for w_ in product(ALPH,repeat=n):
   w=''.join(w_);v=score(decode(w,True))
   nwords+=1
   for b in range(3): real[(b,suffix(w,b))].add(v)
  pred=endings(n)
  assert {t:set(r) for t,r in pred.items()}==dict(real)
  slots+=len(pred)
 return nwords,slots
def bounds(freq,b):
 # No new segmentation from a score: options arise only by exact LMF.
 forced=Counter();result=Counter();samples={}
 for (n,s),c in sorted(freq.items()):
  opts=endings(n)[(b,s)]
  for vals,w in opts.items():
   assert len(w)==n and suffix(w,b)==s
   assert score(decode(w,True))==vals
  choices=sorted(opts)
  # Bigram legal always implies mono legal: possible scores are ordered,
  # and both component minima (and maxima) are attained simultaneously.
  assert (0,1) not in choices
  comb='|'.join(str(x)+str(y) for x,y in choices)
  forced[comb]+=c
  a=choices[0];d=choices[-1]
  result.update({'n':c,'mono_min':a[0]*c,'bi_min':a[1]*c,'mono_max':d[0]*c,'bi_max':d[1]*c,
                 'mono_forced':int(a[0]==d[0])*c,'bi_forced':int(a[1]==d[1])*c})
  samples.setdefault(comb,{'n':n,'suffix':s,'min_example':opts[a],'max_example':opts[d]})
 return {'bounds':result,'attainable_pair_frequencies':forced,'examples':samples}
def cover(ws):
 spec=Counter(ws)
 st={'actual':total(decode(x,True)for x in ws),'suffix_preserved':{}}
 for b in range(3):
  cnt=Counter()
  for w,n in spec.items():cnt[(len(w),suffix(w,b))]+=n
  th=bounds(cnt,b)
  for k in ['mono','bi']:assert th['bounds'][k+'_min']<=st['actual'][k]<=th['bounds'][k+'_max']
  st['suffix_preserved'][str(b)]=th
 return st
def stats():
 nwords,slots=check()
 mono=defaultdict(set)
 for t in UNITS:mono[t[-1]].add(score(decode(t,True))[0])
 assert [t for t in mono if len(mono[t])>1]==['h']
 ds=corpora()
 out={'source_alphabet':''.join(ALPH),'cases_check':nwords,'keys_check':slots,
      'mono_legal_regardless_of_last_unit':sorted(x for x,t in mono.items() if t=={1}),
      'mono_illegal_regardless_of_last_unit':sorted(x for x,t in mono.items() if t=={0}),
      'ambiguous_last':sorted(x for x,t in mono.items() if len(t)>1),
      'published':published(),'cases':{}}
 for k,arr in ds.items():
  ws=[w for f,w in arr]
  out['cases'][k]={'all':cover(ws),'at_least_three':cover([w for w in ws if len(w)>=3])}
 return out
if __name__=='__main__':
 st=stats();save('bounds.json',st)
 print(st['published'])
 print('MONO always',st['mono_legal_regardless_of_last_unit'])
 for k,z in st['cases'].items():
  for name,r in z.items():
   print(k,name,r['actual'])
   for b,details in r['suffix_preserved'].items():
    p=details['bounds']
    print(b,[(a,p[a],round(p[a]/p['n'],5)) for a in ['mono_min','bi_min','mono_forced','bi_forced']])


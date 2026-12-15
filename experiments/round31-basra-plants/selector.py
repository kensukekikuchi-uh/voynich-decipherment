"""Exhaustive finite interpretation of numbers in Basra V7 §8.6. No asserted meanings."""
from common import *
from math import comb
from itertools import combinations
from collections import namedtuple
T=namedtuple("T","id p group w")
groups=set('HERBAL ASTRO COSMO BALNEO PHARMA RECIPE'.split())
def section(p):
 n=int(re.match('f([0-9]+)',p)[1])
 return ('HERBAL' if n<=56 else 'ASTRO' if n<=66 else 'COSMO' if n<=73 else
  'BALNEO' if 75<=n<=84 else 'PHARMA' if 86<=n<=102 else 'RECIPE' if n>=103 else 'OTHER')
def ok(s,g,y):
 return sum(r.p=='f49v'for r in s)==4 and any(r.p=='f29r'for r in s)and (not y or sum(r.p=='f88v'for r in s)==2)and g.issubset({r.group for r in s})
def choose(n,k):return comb(n,k)if 0<=k<=n else 0
def free(R,n,g,y):
 # Number of labelled subsets of n rows, satisfying required topics
 # by inclusion-exclusion; f29r nonempty is an independent requirement.
 total=0
 req=sorted(g)+['f29r']
 for bits in range(1<<len(req)):
  drop={a for i,a in enumerate(req)if bits>>i&1}
  P=[r for r in R if r.p not in drop and r.group not in drop]
  m=sum(r.p=='f49v'for r in P);k=sum(r.p=='f88v'for r in P)if y else 0
  ways=choose(m,4)*choose(k,2*y)*choose(len(P)-m-k,n-4-2*y)
  total+=(-1)**len(drop)*ways
 return total
def all_selections(R):
 # Deterministic, given the spelling. Order is for iteration, not ranking.
 w=sorted({r.w for r in R})
 for m in range(1<<len(w)):
  a={v for i,v in enumerate(w)if m>>i&1}
  yield a,frozenset(r for r in R if r.w in a)
def check(R,n,g,y,exceptions):
 sizes=Counter();sols=[]
 for a,c in all_selections(R):
  if not ok(c,g,y):continue
  sizes[len(c)]+=1
  if len(c)==n:sols.append(sorted(a))
 d={'n':n,'must_include':sorted(g),'require_f88v_x2':y,'type_subsets':1<<len(set(r.w for r in R)),'qualified_by_size':dict(sizes),'minimum_with_topic_and_folio_only':min(sizes)if sizes else None,'eligible_at_n':len(sols),'free_row_subsets':free(R,n,g,y)}
 if sols:
  d['min_exceptions']=0
 elif exceptions:
  ways=set();toggled=Counter();cum=0
  for a,c in all_selections(R):
   if abs(len(c)-n)!=1:continue
   for r in R:
    t=c^{r}
    if len(t)==n and ok(t,g,y):
     ways.add(t);toggled[r.id]+=1;cum+=1
  assert ways,'Need additional exception depth'
  d.update(min_exceptions=1,one_exception_distinct_selections=len(ways),one_exception_type_flip_pairs=cum,one_exception_which_ids=toggled)
 return d
def test():
 # Competing group and presence constraints, checked by brute force over
 # every subset of twelve labelled occurrences. No language assumptions.
 R=[T(i,p,section(p),'a')for i,p in enumerate(['f49v']*5+['f29r']*2+['f88v']*3+['f80r']*2)]
 for g in [set(),{'HERBAL','BALNEO'},{'PHARMA','BALNEO'},{'COSMO'}]:
  for y in [False,True]:
   for n in range(len(R)+1):
    assert sum(ok(s,g,y)for s in combinations(R,n))==free(R,n,g,y)
test()
O=json.loads(Path('counts.json').read_text())
P=json.loads(Path('divide.json').read_text())
q=O['comparison']['ch-uga']['rows']
R=[T(d['token_id'],d['folio'],d['section'],d['eva'])for d in q]
assert all(r.group==section(r.p) for r in R)
A=list(R)
for (p,para,ln),x,z in P['all_plant_changed_match_slots']:
 assert x==[]
 for form,s in z:
  if s=='ch-uga':A.append(T(f'{p}.{para}.{ln}',p,section(p),form))
assert len(A)==P['plant']['all']['v17']['ch-uga']
fixed=frozenset(r for r,u in zip(R,q) if u['fixed']=='target_F')
def dist_to(rset):
 z={}
 for x in {r.w for r in R}:
  w=sum(r.w==x for r in R);a=sum(r.w==x for r in rset)
  z[x]=[a,w,min(a,w-a)]
 return sum(m for a,w,m in z.values()),z
def changes_to_geography(R,source,g,y):
 for k in (0,1,2,3):
  tot=0
  for lost in combinations(source,k):
   for gain in combinations(set(R)-source,k):
    if ok((source-set(lost))|set(gain),g,y):
     tot+=1
  if tot:return {'drops':k,'additions':k,'ways':tot}
 raise ValueError
d={'free_lookup_reduction':{'f49v':Counter(r.w for r in R if r.p=='f49v'),'f29r':Counter(r.w for r in R if r.p=='f29r'),'f88v':Counter(r.w for r in R if r.p=='f88v'),'BALNEO':Counter(r.w for r in R if r.group=='BALNEO'),'all':Counter(r.w for r in R)},
'fixed_from_any_type_list':dist_to(fixed),'n_fixed':len(fixed),'fixed_meets_topic_and_folio':ok(fixed,groups,False)}
for y in (False,True):
 key='main_plus_f88v' if y else 'main'
 d[key]={'strict':check(R,57,groups,y,True),
         'no_B':check(R,57,groups-{'BALNEO'},y,False),
         'no_topic_count':check(R,57,set(),y,False),
         'sensitivity_plant':check(A,57,groups,y,False),
         'fixed_minimum_changes_preserve_57':changes_to_geography(R,fixed,groups,y)}
positive={'choky','chokchy','cheoky','cheokam'}
planted=frozenset(r for r in R if r.w in positive)
assert ok(planted,groups,True)
d['positive_selector']=check(R,len(planted),groups,True,True)
assert d['positive_selector']['eligible_at_n'] and d['positive_selector']['min_exceptions']==0 and d['positive_selector']['free_row_subsets']
dump(d)

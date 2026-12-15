"""Exact conditioned enumeration for the published four development strings.
The downloaded comparator is parsed for whitelisted literals ONLY; never executed."""
import ast,hashlib,itertools,json,math,os,random,re
from pathlib import Path
from fractions import Fraction
from collections import Counter
from functools import lru_cache
D=Path(os.environ.get('NEREUS_SKY','/tmp/vm-units/nsky'))
F=D/'astronomical_cribs_mc.py.raw'
assert hashlib.md5(F.read_bytes()).hexdigest()=='5a42d285a88b18e1371b292c3c73a23e'
def out(n,d):
 s=json.dumps(d,indent=1,sort_keys=True,ensure_ascii=False)+'\n';p=Path(n)
 if not p.exists():p.write_text(s)
 elif s!=p.read_text():raise AssertionError('nonreproduction: '+n)
def read_source():
 wanted={'GREEK_OUTPUT_POOL','EVA_INPUT_SYMBOLS','POSITIONAL','STAR_CLUSTER_LEXEMES','BRIGHT_STAR_LEXEMES','SEA_LEXEMES','CANONICAL','EXPECTED_CRIBS'}
 parsed={}
 for n in ast.parse(F.read_text()).body:
  if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name):
   k=n.targets[0].id
   if k in wanted:parsed[k]=ast.literal_eval(n.value)
   if k=='ICONOGRAPHIC_SLOTS':
    slots=[(ast.literal_eval(t.elts[0]),t.elts[2].id)for t in n.value.elts]
 assert set(parsed)==wanted
 return parsed,slots
data,SLOTS=read_source()
pool=data['GREEK_OUTPUT_POOL'];symbols=data['EVA_INPUT_SYMBOLS'];final=data['POSITIONAL']
S=len(pool);early=set(symbols[:S]);assert len(set(pool))==S and len(symbols)==len(set(symbols))
can=data['CANONICAL'];expected=data['EXPECTED_CRIBS']
assert [w for w,g in SLOTS]==list(expected)
assert [len(data[g])for w,g in SLOTS]==[10,10,14,9]
skel={expected[SLOTS[i][0]]for i in (1,2)}
assert all(any(x in line and '[SKEL]'in line for line in F.read_text().splitlines())for x in skel)
def split(w):
 coded=[]
 while w:
  unit=next((u for u in symbols if w.startswith(u)),None)
  assert unit is not None,w
  w=w[len(unit):]
  coded.append(unit+('_final' if not w and unit in final else ''))
 return tuple(coded)
U=tuple(split(w)for w,g in SLOTS)
def val(u,m):return ''.join(m[a]for a in u)
def letters(u,targets,pool,early):
 # For an output string find every segmentation whose Greek pieces are main-pool
 # entries and whose assignments respect repeated symbols and early injectivity.
 answer=set()
 def go(i,rest,use,taken):
  if i==len(u):
   if not rest:answer.add(tuple(sorted(use.items())))
   return
  if len(rest)<len(u)-i:return
  a=u[i]
  if a in use:
   p=use[a]
   if rest.startswith(p):go(i+1,rest[len(p):],use,taken)
   return
  for p in pool:
   if rest.startswith(p)and(a not in early or p not in taken):
    go(i+1,rest[len(p):],{**use,a:p},taken|{p}if a in early else taken)
 for target in targets:go(0,target,{},set())
 return sorted(answer)
def denominator(keys,early=early,S=S):
 b=len(set(keys)&early);l=len(set(keys))-b
 return math.perm(S,b)*S**l
def join(rows,alts,early):
 results=set()
 for x in rows:
  a=dict(x);taken={a[c]for c in a if c in early}
  for b in alts:
   if any((c in a and a[c]!=v)or(c not in a and c in early and v in taken)for c,v in b):continue
   results.add(tuple(sorted((a|dict(b)).items())))
 return results
def exact(units,targets,pool,early):
 N=len(units)
 pos=[letters(u,t,pool,early)for u,t in zip(units,targets)]
 sub={0:{()}};p={0:Fraction(1)}
 for mask in range(1,1<<N):
  bit=mask&-mask;i=bit.bit_length()-1
  rows=join(sub[mask^bit],pos[i],early)
  common=set(v for j,u in enumerate(units)if 1<<j&mask for v in u)
  assert all(set(dict(r))==common for r in rows)
  sub[mask]=rows;p[mask]=Fraction(len(rows),denominator(common,early,len(pool)))
  for row in rows:
   for j,u in enumerate(units):
    if mask&1<<j:assert val(u,dict(row))in targets[j]
 # Inclusion-exclusion over overlapping hit events, exact probability mass.
 dist=[sum((-1)**(mask.bit_count()-k)*math.comb(mask.bit_count(),k)*z for mask,z in p.items()if mask.bit_count()>=k)for k in range(N+1)]
 assert min(dist)>=0 and sum(dist)==1 and dist[N]==p[(1<<N)-1]
 return p,sub,dist
def frac(x):return {'ratio':str(x),'prob':float(x)}
def sample():
 # Tiny example has variable-width emissions, repeated first input, independent late
 # output, a shared sign, collisions, and a nonzero all-hit event.
 pool=('A','B','AB');early={'x','y','z'};units=(('x','x'),('x','y','e'),('e','z'));targets=({'AA','BB'},{'AABB','ABB','BAB'},{'BAB','BB','ABA'})
 p,sub,d=exact(units,targets,pool,early)
 direct=Counter()
 for v in itertools.permutations(pool):
  for last in pool:
   m=dict(zip(('x','y','z','e'),v+(last,)))
   direct[sum(val(u,m)in t for u,t in zip(units,targets))]+=1
 assert d==[Fraction(direct[i],direct.total())for i in range(4)]and d[3]>0,(d,direct)
 return {'toy_full_search':dict(direct),'exact_ratios':[str(x)for x in d]}
def scenarios():
 whole=set.union(*(data[k]for w,k in SLOTS))
 return {(('pooled'if union else 'role')+('.lex'if restricted else '.all')):
         [((whole if union else data[k]) - (skel if restricted else set()))for w,k in SLOTS]
         for union in [False,True]for restricted in [False,True]}
def summary():
 toy=sample();N=len(U);uall=set().union(*map(set,U))
 assert all(val(u,can)==expected[w]for u,(w,g)in zip(U,SLOTS))
 cp={c:can[c]for c in uall}
 assert len({cp[c]for c in uall&early})==len(uall&early)
 # Hold the observed code *assignments* for the other three fixed, without claiming
 # their individual alignment could have been inferred uniquely from plaintext.
 overlap={}
 for i,(w,g)in enumerate(SLOTS):
  know=set().union(*(set(u)for j,u in enumerate(U)if i!=j))
  missing=set(U[i])-know
  choices=math.perm(S-len(know&early),len(missing&early))*S**len(missing-early)
  reached=letters(U[i],{expected[w]},pool,early)
  fits=join({tuple(sorted((c,cp[c])for c in know))},reached,early)
  overlap[w]=dict(consumed=U[i],output=expected[w],skel=expected[w]in skel,not_in_others=sorted(missing),choices_for_new_assignments=choices,raw_hit_giving_other_assignments=frac(Fraction(len(fits),choices)))
 results={}
 for name,targets in scenarios().items():
  p,rows,dist=exact(U,targets,pool,early)
  info={}
  for i,(w,g)in enumerate(SLOTS):
   single=rows[1<<i]
   hit=set(val(U[i],dict(u))for u in single)
   info[w]=dict(targets=len(targets[i]),reachable=len(hit),canonical_in_set=expected[w]in targets[i],paths=len(single),raw_conditional=frac(p[1<<i]))
  subs={'+'.join(w for i,(w,g)in enumerate(SLOTS)if 1<<i&mask):dict(joint_assignments=len(rows[mask]),**frac(prob))for mask,prob in p.items()if mask}
  results[name]=dict(individual=info,intersections=subs,exact_hits=[frac(v)for v in dist],full=frac(dist[-1]),maximum_hits=max(i for i,v in enumerate(dist)if v))
 author_prod=math.prod(Fraction(len(data[g]),S**max(3,len(w)//2+2))for w,g in SLOTS)
 return dict(toy=toy,assignments=dict(symbols=len(symbols),pool=S,ordinary_consumed=sorted(uall&early),independent_consumed=sorted(uall-early),all_consumed=len(uall),raw_assignment_denominator=denominator(uall)),overlap=overlap,authors_product_heuristic=frac(author_prod),scenarios=results)
def main():
 d=summary();out('exact.json',d)
 print(d['assignments'],d['overlap'],d['authors_product_heuristic'])
 for k,v in d['scenarios'].items():
  print(k,v['maximum_hits'],v['full'],[(a,b['reachable'],b['paths']) for a,b in v['individual'].items()])
if __name__=='__main__':main()


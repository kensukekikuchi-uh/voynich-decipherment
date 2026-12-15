"""Exact inverse counts of table outputs, preserving original written symbols.
Each Greek/K-shaped output token has one or more of (uppercase, apostrophe, ∠);
never strip punctuation before inversion. Only the raw map: not morphology.
"""
from decode import RULES,FINAL,VALID,validate,steps,decode,output
from itbase import read_rows
from comparison import align
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
from itertools import product
import json,re
L=max(map(len,RULES))
assert L==4 and all(RULES.values()) and all(FINAL.values())
order=sorted(RULES,key=lambda u:-len(u))
ends=defaultdict(list)
for final in (False,True):
 for unit in RULES:
  v=output(unit,final);ends[(final,v[-1])].append((unit,v))
longer={u:[s[len(u):] for s in order if len(s)>len(u) and s.startswith(u)] for u in order}
def add(D,p,n,examples):
 if p not in D:D[p]=n,tuple(examples)[:3]
 else:
  k,ex=D[p]
  D[p]=k+n,(ex+tuple(examples))[:3]
@lru_cache(None)
def inverse(g,residual=False):
 """Counts and ≤3 exact witnesses; suffix prefix state ≤3 EVA.
 Forward LMF is deterministic. Different backwards segmentations cannot
 double-count any accepted full surface since all token boundaries have
 to agree with its greedy forward parse. Each rule emits ≥1 character.
 """
 assert g
 n=len(g)
 table=[{} for _ in range(n+1)]
 table[n]['']=(1,('',))
 for i in range(n,0,-1):
  for p,(number,ex) in table[i].items():
   for unit,v in ends[(i==n,g[i-1])]:
    start=i-len(v)
    if start<0 or g[start:i]!=v:continue
    if unit=='c' and not residual and not (i==n and start==0):continue
    if any(p.startswith(rem) for rem in longer[unit]):continue
    new=(unit+p)[:L-1]
    add(table[start],new,number,(unit+t for t in ex))
 count=sum(k for k,ex in table[0].values())
 ws=tuple(w for k,ex in table[0].values() for w in ex)[:3]
 assert min(3,count)==len(ws)==len(set(ws)) and all(decode(w,residual)==g for w in ws)
 return count,ws
def short_check(mode):
 # Separately enumerate every string built from 1..3 chunks and forward
 # decode each distinct result, including greedy joins. This covers every
 # valid Greek output of lengths 1..3 by the nonempty emission invariant.
 words={''.join(q) for n in (1,2,3) for q in product(RULES,repeat=n)}
 counts=Counter()
 for w in words:
  y=decode(w,mode)
  if '?' not in y and len(y)<=3: counts[y]+=1
 for y,num in counts.items():
  assert inverse(y,mode)[0]==num, (y,num,inverse(y,mode))
 # Also check all possible short output strings, including absent ones.
 alphabet=sorted(set(''.join([*RULES.values(),*FINAL.values()])))
 nchecked=0
 for k in (1,2,3):
  for g in product(alphabet,repeat=k):
   y=''.join(g);nchecked+=1
   assert inverse(y,mode)[0]==counts[y]
 # independent exhaustive small overlap subset includes length≥4 sources
 cc=0
 for n in range(1,6):
  for w in product('schioaly',repeat=n):
   q=''.join(w);y=decode(q,mode)
   if '?' not in y:
    assert inverse(y,mode)[0]>0
    cc+=1
 return dict(distinct_chunk_words=len(words),short_output_count=nchecked,distinct_positive_outputs=len(counts),
             number_of_short_preimages=sum(counts.values()),longer_word_roundtrip_cases=cc)
def dis(hist):
 return {str(k):hist[k] for k in sorted(hist)}
def audit(mode):
 checks=short_check(mode)
 src=defaultdict(lambda:defaultdict(list));arch=defaultdict(list)
 unknowns=Counter()
 for loc,tag,body,tokens,target in align():
  for i,x in enumerate((t for t in tokens if t!='-'),1):
   y=decode(x,mode)
   if '?' in y:
    unknowns['source_skipped_unresolved']+=1;continue
   src[y][x].append(f'{loc}:{i}')
  for j,q in enumerate((q for q in target if q!='-'),1):
   if '?' in q or not re.fullmatch("[Α-Ω∠']+",q):
    unknowns['target_skipped_nonmap_or_unresolved']+=1;continue
   arch[q].append(f'{loc}:{j}')
 gram=Counter();emp=Counter();inst=Counter()
 amb=Counter();examples=[]
 for y,ss in sorted(src.items()):
  r=sorted(ss,key=lambda x:(-len(ss[x]),x))
  cnt,ws=inverse(y,mode);assert cnt>=len(ss)
  n=sum(map(len,ss.values()))
  freq=[len(ss[x]) for x in r]
  gram[cnt]+=1;emp[len(ss)]+=1;inst[cnt]+=n
  if len(ss)>1:
   amb.update({'output_types_with_observed_collisions':1,'source_types_in_collisions':len(ss),
               'token_instances_in_observed_collisions':n,
               'minimum_token_errors_one_word_inverse':n-max(freq)})
   examples.append((n,{'output':y,'observed_types':len(ss),'potential_types':cnt,
                  'witnesses':[(x,len(ss[x]),ss[x][0]) for x in r[:3]]}))
 lost=[]
 acc=Counter();tacc=Counter()
 for y,ls in sorted(arch.items()):
  n,_=inverse(y,mode);acc[n]+=1;tacc[n]+=len(ls)
  if not n:lost.append([y,len(ls),ls[0]])
 return dict(exhaustive_checks=checks,skipped=unknowns,observed_positive_counts={
             'distinct_surface_types':sum(k*v for k,v in emp.items()),'instances':sum(inst.values()),'output_types':len(src),
             'num_preimages_per_type':dis(gram),'num_preimages_per_instance':dis(inst),'num_observed_surfaces_per_type':dis(emp),
             'collisions':amb,'top_witnesses':[s for _,s in sorted(examples,key=lambda x:-x[0])[:8]]},
             deposited_raw={'output_types':len(arch),'output_tokens':sum(tacc.values()),
                 'preimages_per_type':dis(acc),'preimages_per_instance':dis(tacc),'not_in_image_examples':lost[:15]},
             fixtures={x:{'y':y,'count':inverse(y,mode)[0],'witnesses':inverse(y,mode)[1],
                     'observed':dict((q,[len(ls),ls[0]]) for q,ls in sorted(src.get(y,{}).items()))} for x,y in VALID.items()})
def run():validate();return {'primary':audit(False),'residual_c':audit(True)}
if __name__=='__main__':
 st=run()
 Path('inverse.json').write_text(json.dumps(st,sort_keys=True,ensure_ascii=False,indent=2)+'\n')
 for m,a in st.items():
  print(m,a['exhaustive_checks'],a['skipped'])
  d=a['observed_positive_counts']; print(d['distinct_surface_types'],d['output_types'],d['instances'],d['num_preimages_per_type'].get('1'),d['collisions'])
  ar=a['deposited_raw'];print(ar['output_types'],ar['output_tokens'],ar['preimages_per_type'].get('0',0),ar['not_in_image_examples'][:5])
  print(d['top_witnesses'][:2]);print([(k,v['count']) for k,v in a['fixtures'].items()])


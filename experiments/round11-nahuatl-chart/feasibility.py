"""Post-hoc: why both permutation controls get zero. Exact feasibility, not newly trained maps."""
from study import *
import math
def shape(a):return tuple(sorted(len(x)for x in T[a]))
bins=collections.defaultdict(list)
for a in T:bins[shape(a)].append(a)
assert all(len(set(x))==1 for x in bins)
def weights(g,name):
 """Count length-class chart permutations yielding each lexical pair, including duplicate rows."""
 parts={}
 q=0
 for a in g:
  r=q+shape(a)[0]
  piece=name[q:r]
  parts.setdefault(a,set()).add(piece);q=r
 if q!=len(name):return 0
 count=1
 for b in bins.values():
  # Process constrained inputs first, then any bijection of unused indices is allowed.
  focus=[a for a in b if a in parts]
  @functools.lru_cache(None)
  def walk(j,available):
   if j==len(focus):return math.factorial(len(b)-j)
   return sum(walk(j+1,available^(1<<k)) for k,bk in enumerate(b) if available&(1<<k) and parts[focus[j]].issubset(T[bk]))
  count*=walk(0,(1<<len(b))-1)
  if not count:return 0
 return count
def positions(g,name):
 """Count all orderings of the indexed symbols that realize a name, ignoring multiple spellings of one row."""
 z=collections.Counter(g);letters=tuple(sorted(z))
 @functools.lru_cache(None)
 def walk(rem,left):
  if not rem:return int(not sum(left))
  return sum(n*walk(rem[len(o):],left[:j]+(n-1,)+left[j+1:])for j,(a,n)in enumerate(zip(letters,left))if n for o in T[a]if rem.startswith(o))
 return walk(name,tuple(z[x]for x in letters))
def synth():
 g=parse('sadky')
 assert 'nochtli'in outputs(g)
 assert positions(g,'nochtli')==1
 assert positions(g,'nochtaa')==0
 assert weights(g,'nochtli')>0
 assert weights(g,'nochtla')==0
 assert positions(parse('ook'),'aatl')==2 and positions(parse('ook'),'atla')==2
 assert weights(parse('ook'),'aatl')>0 and weights(parse('ook'),'aotl')==0
 assert weights(parse('eok'),'aatl')>0
 assert weights(parse('yyy'),'iyy')==math.prod(math.factorial(len(b))for b in bins.values())
def calc():
 freeze();synth()
 z,A,B,V=lex()
 mask=[x for x in labels()if not x['excluded']and x['decodes']]
 lexicon=sorted(set(A.values()));potentials=[x for x in lexicon if backward(x)]
 names=collections.defaultdict(set);feasible={'same_length_chart_rows':[],'same_signs_permuted':[]}
 for row in mask:
  g=row['symbols'];dist=sum(shape(a)[0]for a in g)
  for name in potentials:
   if len(g)not in backward(name):continue
   names['units'].add(name)
   if len(name)!=dist:continue
   names['output_length'].add(name)
   parts=[];i=0
   for a in g:
    j=i+shape(a)[0];parts.append(name[i:j]);i=j
   if all(p in {v for a in T for v in T[a]}for p in parts):names['piecewise'].add(name)
   if all(any(p in T[b]for b in bins[shape(a)])for p,a in zip(parts,g)):names['piecewise_by_bin'].add(name)
   c=weights(g,name);n=positions(g,name)
   if c:feasible['same_length_chart_rows'].append([row['locus'],name,c])
   if n:feasible['same_signs_permuted'].append([row['locus'],name,n,math.factorial(len(g))])
 # Roman→Gates exact spelling recoverability under same 19-sign constraint, not a bilingual key.
 r=compare(A,B,V);pos=[clean(a['rct'])for v in r['rct_alignment']for a in v['rows']if a['region_correct']]
 arm={'roman_matched':len(pos),'encodable_roman_matches':[s for s in pos if backward(s)],
      'illustrated_encodable':sorted(set(A[k]for k in B).intersection(potentials)),
      'chart_denominator':math.prod(math.factorial(len(b))for b in bins.values()),'n_labels':len(mask),
      'pair_witnesses':feasible,'by_constraint':{g:sorted(h)for g,h in names.items()}}
 print('matched',arm['roman_matched'],arm['encodable_roman_matches'],'illustrated',len(arm['illustrated_encodable']))
 print('bins',arm['chart_denominator'],[(k,len(v),v[:3])for k,v in feasible.items()])
 print('remaining',[(k,len(v),sorted(v)[:4])for k,v in names.items()])
 save(arm,'exact_support.json')
if __name__=='__main__':calc()

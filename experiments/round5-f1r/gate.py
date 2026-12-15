"""No Voynich text is opened here. Independent entrance test only."""
from pathlib import Path
import statistics,json,itertools,hashlib
P=Path(__file__).parent
assert hashlib.sha256((P/'PLAN.md').read_bytes()).hexdigest()=='6758972ed9812a7f562e4dfd1efc1a8d7a6380fea5689b63120b421eb0355566'
def clean(s):return s.lower().replace('j','i').replace('v','u')
def load(name):
 return [l.split() for l in (P/name).read_text().splitlines() if l and not l.startswith('#')]
def accepted(s):return '?' not in s
forms='pisces aries taurus gemini cancer leo virgo libra scorpio sagittarius'.split()
T=''.join(map(clean,forms))
def gate(seq):
 k=set(clean(''.join(seq)));ok=[s for s in forms if set(clean(s))<=k]
 vowels=len(k&set('aeiou'));coverage=sum(c in k for c in T)
 return {'known':''.join(sorted(k)),'n':len(k),'vowels':vowels,'chars':coverage,'denominator':len(T),'coverage':coverage/len(T),'full_words':ok,'meets_numeric_minima':len(k)>=10 and vowels>=3 and coverage/len(T)>=.75 and len(ok)>=4}
readings={f:load(f+'.txt') for f in ['readerC','readerLg','author']}
# Each reader already grouped rows by physical bodies; no columns are shifted to rescue missing rows.
# Global half-period upper bound taken from the common, directly visible a-f series of the two high-res readers.
periods=[]
for s in ['readerC','readerLg']:
 ys=[int(y) for y,l,m,r in readings[s] if l in ('a','b','c','d','e','f')]
 periods.extend([b-a for a,b in zip(ys,ys[1:])])
half=statistics.median(periods)/2
def align(first,second):
 def row(Y,R):
  d=[r for r in R if abs(int(r[0])-int(Y))<=half];return d[0] if len(d)==1 else None
 pairs=[]
 for a in readings[first]:
  b=row(a[0],readings[second])
  if b is None or row(b[0],readings[first])!=a: continue
  vals=[s if s==t else '?' for s,t in zip(a[1:],b[1:])]
  pairs.append([int(a[0]),int(b[0]),*vals])
 ans={'same_physical_row':pairs, 'confirmed_L':' '.join(z[2] for z in pairs if accepted(z[2])), 'confirmed_R':' '.join(z[4] for z in pairs if accepted(z[4]))}
 for side,loc in [('L',2),('R',4)]:
  candidates={(clean(a[loc]),a[3]) for a in pairs if accepted(a[3]) and accepted(a[loc])}
  key={x:y for x,y in candidates if all((x==a)==(y==b) for a,b in candidates)}
  ans[side]=dict(mapping=key,gate=gate(key))
 return ans
out={'spacing_intervals':periods,'median_half_spacing':half,'pairs':{u+'_'+v:align(u,v) for u,v in itertools.combinations(readings,2)}}
d=load('editorial.txt')
out['printed_unquestioned_optimistic']={n:gate(r[j] for r in d if r[1]=='clear' and accepted(r[j])) for j,n in [(0,'L'),(2,'R')]}
# Coarse uncertainty boxes in ordinary Yale view, manuscript dimensions 22.5x16 or 23.5x16.2 cm. Compare to McCrone table 1 specimen 20.
out['possible_offset_from_right_and_top_cm']={}
for name,(x,y) in [('apparent_left_a',(2425,643)),('apparent_right_a',(2650,520))]:
 def box(centre,edge,length,mm):
  z=[abs((edge+i)-(centre+j))*m/l for i,j,m,l in itertools.product([-25,25],[-20,20],mm,length)]
  return [min(z),max(z)]
 out['possible_offset_from_right_and_top_cm'][name]=dict(right=box(x,2750,(2350,2550),(16,16.2)),top=box(y,150,(3490,3690),(22.5,23.5)))
assert not any(o[k]['gate']['meets_numeric_minima'] for o in out['pairs'].values() for k in ['L','R'])
assert not any(o['meets_numeric_minima'] for o in out['printed_unquestioned_optimistic'].values())
out['panel_search']='NOT RUN'
print(json.dumps(out,ensure_ascii=False,indent=2))


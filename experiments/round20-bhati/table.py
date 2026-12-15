"""Finite inverse of explicit surface readings in DOI:10.5281/zenodo.24216189, pp.4-5."""
from collections import defaultdict
from functools import lru_cache
from itertools import product
import json
# Source aliases, I M F. A dash is no explicitly spelt sound, not epsilon.
TAB="""qo recipe/quarta - -
t tr/dr t/d -
p pr/ph/pl p/b -
k cr/cl/qu c/k/g -
f fr/fl/sp s/sh/z -
o ad/ab/al o/a o
e/ch c/k e et/ce
ee/sh ex ee/ae ae
l l l al/el
r r r or/er
in/iin in m/n am/em/en
9/y con/com - us/um
y et i/y i/is
dy/ky - - te/tur
d/8 et/cum d/th -
v/u v/u v/u -
s s s as/es"""
classes=(('c','k','g','q'),('p','b','f','v'),('t','d'),('s','sh','z'))
@lru_cache(None)
def widen(y):
 if not y:return {''}
 answer={y[0]+z for z in widen(y[1:])}
 for cl in classes:
  for v in cl:
   if y.startswith(v):answer.update(t+z for z in widen(y[len(v):])for t in cl)
 return answer
scopes=('literal','classes','unpositioned','envelope')
@lru_cache(None)
def table(scope='literal'):
 out={k:defaultdict(set) for k in 'IMFS'}
 for line in TAB.splitlines():
  x,*v=line.split();assert len(v)==3
  for a in x.split('/'):
   for mark,y in zip('IMF',v):
    if y=='-':continue
    for b in y.split('/'):
     for role in ('IMF' if scope in ('unpositioned','envelope')else mark):
      out[role][a].update(widen(b) if scope in ('classes','envelope')else {b})
 for part in 'IF':
  for x,ys in out[part].items():out['S'][x].update(ys)
 return {part:{x:sorted(ys) for x,ys in d.items()}for part,d in out.items()}
def role(first,last):
 return ('S' if last else 'I')if first else ('F' if last else 'M')
def align(seq,snd,scope):
 assert len(seq)==len(snd)
 return [(i+1,x,y)for i,(x,y)in enumerate(zip(seq,snd))if y not in table(scope)[role(i==0,i+1==len(seq))].get(x,())]
@lru_cache(None)
def paths(t,scope,first=True):
 # Enumerate all legal (surface unit, output) paths; strict progress on t.
 pool=[]
 for last in (False,True):
  for x,ys in table(scope)[role(first,last)].items():
   for y in ys:
    if last and y==t:pool.append(((x,y),))
    if not last and len(y)<len(t)and t.startswith(y):
     pool.extend(((x,y),)+q for q in paths(t[len(y):],scope,False))
 return tuple(pool)
def inverse(t,scope):
 return sorted({''.join(x for x,y in p)for p in paths(t,scope)})
@lru_cache(None)
def emits(seq,t,scope,first=True):
 # Different direction: advance a source string and confirm the whole target.
 for last in (False,True):
  for x,ys in table(scope)[role(first,last)].items():
   if not seq.startswith(x):continue
   if last and x==seq and t in ys:return True
   if not last and len(x)<len(seq):
    for y in ys:
     if t.startswith(y)and emits(seq[len(x):],t[len(y):],scope,False):return True
 return False
def readout(seq,scope):
 return list(product(*(table(scope)[role(i==0,i+1==len(seq))].get(x,())for i,x in enumerate(seq))))
def parse(s):
 return list(product(*(x.split('/')for x in s.split())))
examples={
 'f2r':('in/iin e/ch in/iin o p o r','n e n u ph a r'),
 'f2v':('f e/ch k o k o l','s/sh e c/q a c/q u l'),
 'f3r':('o k o r 9/y','a c o r us')}
targets={'f2r':['nenuphar','nenufar','nenupharis'],'f2v':['secacul','shaqaqul','scecacul','secaculi'],'f3r':['acorus','acorum','acori']}
def native():
 return {k:sorted({''.join(x)for x in parse(s)})for k,(s,t) in examples.items()}
def declared(scope):
 result={}
 for key,(ss,tt) in examples.items():
  S,T=parse(ss),parse(tt);d={}
  for y in T:
   mismatches=[align(x,y,scope)for x in S]
   assert len({tuple((i,v)for i,k,v in r)for r in mismatches})==1
   d[''.join(y)]=dict(missing_positions=mismatches[0],aliases=len(S))
  possible=set()
  # Count all readings of the first declared path only when limited;
  # alias y vs 9 adds readings, handled by exact forward tests below.
  if scope=='literal':
   for v in S:possible.update(''.join(z)for z in readout(v,scope))
  result[key]=dict(alignments=d,stated_targets={t:sum(emits(''.join(v),t,scope)for v in S)for t in targets[key]},literal_path_surfaces=sorted(possible) if scope=='literal' else None)
 return result
def controls():
 # Cover every single allowed event once with synthetic generic anchors.
 checks=0
 for mark,D in table().items():
  for x,ys in D.items():
   for y in ys:
    pair={'I':(x+'l',y+'al'),'M':('l'+x+'l','l'+y+'al'),'F':('l'+x,'l'+y),'S':(x,y)}[mark]
    assert emits(*pair,'literal') and pair[0] in inverse(pair[1],'literal'),pair
    checks+=1
 assert not emits('o','u','envelope')
 assert not emits('okory','acorus','literal')
 assert ('f','e','k','o','k','o','l') in parse(examples['f2v'][0])
 hits=0
 for key,(ss,tt)in examples.items():
  for seq in parse(ss):
   for pronunci in readout(seq,'literal'):
    x=''.join(seq);y=''.join(pronunci)
    assert emits(x,y,'literal') and x in inverse(y,'literal')
    hits+=1
 # Exhaustive 1,2-unit check of both whole-word and split-unit valid decodes.
 n=0
 U=sorted(set().union(*[set(d)for d in table().values()]))
 for m in (1,2):
  for seq in product(U,repeat=m):
   x=''.join(seq)
   for ys in readout(seq,'literal'):
    y=''.join(ys);assert x in inverse(y,'literal')and emits(x,y,'literal')
    n+=1
 return dict(event_controls=checks,displayed_path_controls=hits,short_paths_controls=n)
def test():
 out={'controls':controls(),'inputs':native(),'rows':{}}
 for scope in scopes:
  row={'paths':declared(scope),'globally_possible':{}}
  for leaf,ts in targets.items():
   for t in ts:
    forms=inverse(t,scope)
    assert all(emits(xx,t,scope)for xx in forms)
    row['globally_possible'][t]=dict(n_paths=len(paths(t,scope)),n_surface=len(forms),surface=forms[:15])
  out['rows'][scope]=row
 return out
if __name__=='__main__':print(json.dumps(test(),indent=1,ensure_ascii=False))

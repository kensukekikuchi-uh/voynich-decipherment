"""Independent direct count on frozen outputs. No original inputs or solver imports."""
from pathlib import Path
from itertools import permutations
from collections import Counter
import json
def read(a):return json.loads(Path(a+'.json').read_text())
def hist(a):return dict(a['hist'])
def tally(x):
 z=0
 for i,n in enumerate(x):
  if not n:continue
  for m in x[i+1:]:
   if m:z+=(m>n)-(m<n)
 return z
def audit():
 d=read('order')
 assert len(d)==9
 mates={104:115,105:114,106:113,107:112,108:111}
 for name,r in d.items():
  for what,x in r.items():
   w={n:[]for n in [103,104,105,106,107,108,111,112,113,114,115,116]}
   for o,v in zip(read('openers')['rows'],x['values'],strict=True):
    w[int(o['folio'][1:-1])].append(v)
   def block(p):return sum([w[i]for i in p],[])
   true=tally(block(w))
   assert true==x['all']['score']
   ph=Counter()
   for p in permutations(mates):
    f=[103,*p,*[mates[j]for j in reversed(p)],116]
    ph[tally(block(f))-x['cross_block']]+=1
   assert dict(ph)==hist(x['paired'])
   if name=='strict'and what=='observed':
    h=Counter(tally(block([*a,*b,116]))-x['cross_block'] for a in permutations([103,*mates])for b in permutations(mates.values()))
    assert h==hist(x['independent'])
  assert r['anti']['paired']['at_least']==120 and r['sorted']['paired']['at_least']<=2 
 def edges(f,inv=False):
  table=[l.split()for l in Path(f).read_text().splitlines()if l.strip()]
  return { (int(v),int(k))if inv else (int(k),int(v))for k,q in table for v in q.split(',')if v!='-' }
 a=edges('vs.tsv',True);b=edges('sv.tsv')
 for attr,ids in [('all',set(range(1,41))),('primary',set(range(2,19))|set(range(25,39)))]:
  m=read('positive')[attr];ls=sorted(ids)
  assert len([x for x in a&b if x[0]in ids])==m['edge_sum']
  cyclic=[sum((ls[(ls.index(i)+k)%len(ls)],j)in a for i,j in b if i in ids)for k in range(len(ls))]
  assert cyclic==[r[0]for r in m['rotations']]
 print('Verified: 9 cases x 3 signed distributions for every paired nesting and all 86400 independent primary variants; paired cross-reference counts and rotations.')
if __name__=='__main__': audit()

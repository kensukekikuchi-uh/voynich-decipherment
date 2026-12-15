"""Conditional test of listed chapter order, not evidence for or against an unlisted hybrid."""
from common import *
from itertools import combinations,permutations,product
from math import comb
from functools import lru_cache
OPEN=json.loads(Path('openers.json').read_text())['rows']
FACES=[s['folio']for s in OPEN]
assert FACES==[f'f{n}{side}'for n in [*range(103,109),*range(111,117)] for side in ('rv' if n!=116 else 'r')]
schedules=[tuple(range(23))]
def faces(nums):
 return [FACES.index(f'f{n}{s}')for n in nums for s in ('rv'if n!=116 else'r')]
paired=[tuple(faces([103,*p,*(219-n for n in p[::-1]),116]))for p in permutations(range(104,109))]
apart=[[tuple(faces(p))for p in permutations(range(103,109))],[tuple(faces([*p,116]))for p in permutations(range(111,116))]]
assert paired[0]==apart[0][0]+apart[1][0]==tuple(range(23))
assert all(sorted(p)==list(range(23))for p in paired)
def tally(v):
 w=[n for n in v if n is not None]; n=len(w); t=sum(comb(k,2)for k in Counter(w).values()); c=sum(a<b for a,b in combinations(w,2)); d=comb(n,2)-t-c
 return dict(n=n,tie=t,asc=c,desc=d,score=c-d)
def distribution(h,s):
 tot=sum(h.values())
 return dict(at_least=sum(c for k,c in h.items() if k>=s),tied=h[s],total=tot,min=min(h),max=max(h),hist=sorted(h.items()))
def test(v):
 v=list(v); a=tally(v[:12]);b=tally(v[12:]); c=tally(v); z=a['score']+b['score'];cross=c['score']-z
 singles=[tally(v[2*k:2*k+2])['score']for k in range(12)]
 def score(p):
  return tally([v[i]for i in p])['score']
 h=Counter()
 for i in paired:
  within=score(i[:12])+score(i[12:])
  assert score(i)==within+cross
  h[within]+=1
 a1,b1=(Counter(score(p)for p in g)for g in apart)
 h2=Counter()
 for (k,u),(l,w)in product(a1.items(),b1.items()):h2[k+l]+=u*w
 assert sum(h.values())==120 and sum(h2.values())==86400
 return dict(values=v,A=a,B=b,all=c,within=z,cross_block=cross,within_leaf=sum(singles),paired=distribution(h,z),independent=distribution(h2,z))
def permutations_test(v):
 active=sorted(x for x in v if x is not None)
 def placed(w):
  it=iter(w);return [None if x is None else next(it)for x in v]
 return {'observed':test(v),'sorted':test(placed(active)),'anti':test(placed(active[::-1]))}
def variants():
 o=[r['bm']for r in OPEN]
 first=[x[0] if len(x)==1 else None for x in o]
 assert sum(n is not None for n in first)==17
 assert [(i,t)for i,t in enumerate(o)if len(t)>1]==[(3,[46,48]),(7,[53,54]),(11,[39,40])]
 yield 'strict',first
 for x in product(*(t or [None]for t in o)):
  yield '/'.join(str(x[i])for i in (3,7,11)),x
if __name__=='__main__':
 result={id:permutations_test(v)for id,v in variants()}
 assert len(result)==9
 dump(result)


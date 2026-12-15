"""Separate control of the slot optimizer; toy inputs plus the actual external witness."""
import itertools,random,collections,json
from pathlib import Path
import gate

def enumerate_paths(hits):
 # Independent exhaustive non-overlapping interval subsets, including variable widths.
 bars=sorted((s,t,k)for k,resp in hits.items()for s,t in resp)
 seen={''}
 def more(i,pos,cut,key):
  for j in range(i,len(bars)):
   s,t,k=bars[j]
   if k in key or s<pos or t>cut:continue
   seen.add(key+k)
   more(j+1,t,cut if key else s+80,key+k)
 more(0,0,10**9,'')
 return seen
def score(paths,order):
 place={c:i for i,c in enumerate(order)}
 use=[p for p in paths if all(place[x]<place[y] for x,y in zip(p,p[1:]))]
 return max(map(len,use)),max((len(p)for p in use if {'C','E','F'}<=set(p)and {'G','H'}&set(p)),default=0)
def main():
 rng=random.Random(148135)
 for i in range(1100):
  hits={c:[]for c in gate.ORDER}
  for _ in range(rng.randrange(12)):
   u=rng.randrange(110)
   hits[rng.choice(gate.ORDER)].append((u,u+rng.randint(1,2)))
  hits={k:sorted(z)for k,z in hits.items()}
  order=rng.sample(gate.ORDER,8)
  expected=score(enumerate_paths(hits),order)
  got=tuple(len(gate.chain(hits,order,minroles=m))for m in (False,True))
  assert expected==got,(hits,order,expected,got)
 obj=json.loads(Path('gate.json').read_text())
 for tag,gg in obj.items():
  for p,r in gg['pages'].items():
   paths=enumerate_paths(r['events'])
   assert score(paths,gate.ORDER)==(r['score'],r['roles'])
   if p=='135':
    # Independent enumeration of the high-scoring tail; each 8-symbol permutation
    # contains 8 subsequences of length seven. Omit a position in every possible way.
    assert r['score']==7
    goodpaths={c for c in paths if len(c)==7}
    hits=sum(any(k[:j]+k[j+1:]in goodpaths for j in range(8))for k in map(''.join,itertools.permutations('ABCDEFGH')))
    assert hits==gg['tail']==8
 print('1100 independent exhaustive toy checks + 34 observed page checks & 2 ordered tails passed')
if __name__=='__main__':main()

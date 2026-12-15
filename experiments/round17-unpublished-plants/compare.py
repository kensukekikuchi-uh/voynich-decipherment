"""Test the frozen headword inventories. Counts concern the fixed bridge only."""
from pathlib import Path
import sys,os,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'round16-sherwood'))
from ava import PAIRS,MODES,bag,ava,corpus,herbal,windows,sha
from collections import defaultdict,Counter
from functools import lru_cache
for row in (ROOT/'choices.lock').read_text().splitlines():
 digest,name=row.split();assert sha(ROOT/name)==digest
targets=json.loads((ROOT/'choices.json').read_text())
extra=targets.pop('additions')
targets['47v']=['lucernale','polmonaria']
def allowed(m):
 return sorted(set(e for labels in PAIRS[m][0].values() for e in labels))
@lru_cache(maxsize=None)
def feasible(letters,m):
 if not letters:return True
 # Over-approximation: disregard input symbol order, unique glyph classes and lexical segmentation.
 counts=Counter(letters)
 for z in allowed(m):
  if not letters[0] in z:continue
  if Counter(z)-counts:continue
  rem=bag((counts-Counter(z)).elements())
  if feasible(rem,m):return True
 return False
def keys_for(d,m):
 return {p:{a:[e for e in d if feasible(bag(a+e),m)] for a in names} for p,names in targets.items()}
def search(s,m):
 h=herbal();rows=corpus(s);surfaces=sorted(h & set(rows))
 assert set(targets)<=set(surfaces)
 tests=defaultdict(list)
 for p,names in targets.items():
  for n in names:
   for e in ['']+extra:
    if feasible(bag(n+e),m):tests[bag(n+e)].append((p,n,e))
 eligible=Counter();mapped=Counter()
 hits=defaultdict(list)
 for fol in surfaces:
  for loc,seq in windows(rows[fol]):
   eligible[fol]+=1
   vals=ava(seq,m)
   if vals:mapped[fol]+=1
   for k in {bag(x) for x in vals}:
    if k not in tests:continue
    for p,n,e in tests[k]:
     hits[p,n,e].append((fol,loc,'.'.join(seq),sorted(x for x in vals if bag(x)==k)))
 score={}
 for p,names in targets.items():
  t={}
  for n in names:
   for e in ['']+extra:
    a=hits[p,n,e]
    if e and not a:continue
    z=[q for q in a if q[0]==p]
    t[n+('+'+e if e else '')]={'own_n':len(z),'n_pages':len(set(q[0] for q in a)), 'n_occ':len(a),'locations':a}
  score[p]={'own_clean_windows':eligible[p],'own_full_windows':mapped[p],'tests':t}
 return dict(herbal_faces=len(surfaces),all_clean_windows=sum(eligible.values()),all_full_windows=sum(mapped.values()),by_target=score)
def main():
 report={}
 for mode in MODES:
  base=keys_for([''],mode)
  plus=keys_for(extra,mode)
  print(mode,'exact',base,'relaxed',plus)
  r={'base':base,'extra':plus,'alphabet':allowed(mode)}
  for s in ('ZL','IT','RF','VT'):
   a=search(s,mode)
   where=[(p,k,v['own_n'],v['n_pages']) for p,x in a['by_target'].items() for k,v in x['tests'].items() if v['n_pages']]
   print(s,a['herbal_faces'],a['all_full_windows'],'/'.join(str(x['own_full_windows']) for x in a['by_target'].values()),where[:20])
   r[s]=a
  report[mode]=r
 out=ROOT/'result.json'
 out.write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
 print(sha(out))
if __name__=='__main__':main()

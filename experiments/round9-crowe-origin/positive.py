"""Supplementary checks: the loop detects genuine cases and one chart reuse."""
from audit import test, lev
from pathlib import Path
import json
r=test()
s=r['slots']
# A positive control for the repeat-marking operation: three independent representations of each.
assert all(s[n]['F14']==s[n]['F15']==[s[n]['IT'],s[n]['ZL']]==[s[n]['IT']]*2 for n in [10,13])
# These two real occurrences each have *two printed representations*, not independent MS408 copies.
def ordered_equal(x):return sum(1 for i in range(len(x)) for j in range(len(x)) if i!=j and x[i]==x[j])
result={}
for ed in ['IT','ZL']:
 inner=list(r[ed]['inner'].values())
 assert len(inner)==10
 assert ordered_equal(inner)==0
 # In any position, copy the second occurrence of another extant inner label. The assay must detect exactly one unordered pair.
 passed=0
 for i in range(10):
  for j in range(10):
   if i==j:continue
   v=inner.copy();v[i]=inner[j]
   assert ordered_equal(v)==2;passed+=1
 # Verify under explicitly permissive label deletion affix: if allow arbitrary loss of final y on two strings, can the *specified* repeat be recovered?
 target=r['forced_repeat']
 dropY=[n for n,t in r[ed]['inner'].items() if t==target or t==target+'y']
 assert sorted(dropY)==[23]
 result[ed]={'copy_positive_90':passed, 'crossfigure_positive_occurrences':[10,13], 'target_after_optional_y_removal':dropY,
 'remaining_placed_EVA_edit_lower_bound_if_dropping_y':sum(min(lev(x,target),lev(x.removesuffix('y'),target)) for k,x in r[ed]['assigned_repeat_slots'].values())}
Path('positive.json').write_text(json.dumps(result,indent=1)+'\n')
print(result)

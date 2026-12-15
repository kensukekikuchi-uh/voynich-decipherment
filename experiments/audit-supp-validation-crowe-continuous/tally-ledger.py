#!/usr/bin/env python3
"""Repeat the corrected unconditioned-output tally without the full underlying article/hand ledger."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,hashlib,json,sys
p=Path(sys.argv[1])
hash20=lambda s:hashlib.sha256(s.encode('utf-8')).hexdigest()[:20]
q=list(csv.DictReader(p.open(encoding='utf-8'),delimiter='\t'))
assert len(q)==95
assert len({(x['table'],x['unit'],x['row']) for x in q})==95
hit=next(r for r in q if (r['table'],r['unit'],r['row'])==('f67v1','4','3'))
assert hit['arabic_id']==hash20('قفادة')
store={}
for mode in ('original','corrected','typo_excluded'):
 if mode=='corrected':hit['arabic_id']=hash20('ققادة')
 selected=q if mode!='typo_excluded' else [r for r in q if r is not hit]
 store[mode]={}
 for tab in ('f2r','f67v1'):
  seen=defaultdict(Counter)
  counted=[r for r in selected if r['table']==tab]
  for r in counted:
   if r['arabic_id']!='-':seen[r['roman_id']][r['arabic_id']]+=1
  collisions=[v for v in seen.values() if len(v)>1]
  store[mode][tab]={"rows":len(counted),"arabic":sum(sum(v.values()) for v in seen.values()),
    "roman_types":len(seen),"repeated":sum(sum(v.values())>1 for v in seen.values()),
    "nonunique":len(collisions),"least_loss":sum(sum(v.values())-max(v.values()) for v in collisions)}
print(json.dumps(store,indent=2,sort_keys=True))

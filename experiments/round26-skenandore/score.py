from pathlib import Path
from collections import Counter
import json, hashlib
H=Path(__file__).resolve().parent
A=json.loads((H/'crowns.json').read_text())
B=json.loads((H/'readers.json').read_text())
assert A['plate_sha256']==B['plate_sha256']
r=A['rows']
target=[i for i,x in enumerate(r)if x[1:3]==['f31r.13.w3',2]]
assert target==[8]
gt=[w[3] for w in r]
out=[]
for reader in B['readers']:
 p=reader['calls']
 assert len(p)==len(gt)==15 and set(p)<=set('kt?')
 others=[j for j in range(15)if j not in target]
 q=Counter('unclear'if p[j]=='?'else 'same'if p[j]==gt[j]else 'different' for j in others)
 assert len(others)==14
 out.append({'target_index':9,'unscored_target':p[8],'comparison_only':q,
  'by_control_label':{c:Counter(p[j]for j in others if gt[j]==c)for c in 'tk'}})
print(json.dumps(out,indent=1))

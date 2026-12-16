#!/usr/bin/env python3
"""Post-result descriptive prevalence, not a prior statistical test."""
from pathlib import Path
import json,sys,hashlib
from count import ED,page,parts,valid

out={}
r=Path(sys.argv[1])
for ed,(path,digest) in ED.items():
 b=(r/path).read_bytes();assert hashlib.sha256(b).hexdigest()==digest
 ans=[]
 for face,pos,mark,raw in page(b):
  if mark[1:] not in ('P0','Pc'):continue
  for i,seg in enumerate(parts(raw,'split'),1):
   ans.extend((face,pos,i,j+1)for j in range(len(seg)-1)if seg[j:j+2]==['daiin','cthy'])
 out[ed]={'matches':ans,'n_outside_advertised_faces':sum(x[0] not in {'f3r','f9v'}for x in ans)}
print(json.dumps(out,indent=2,sort_keys=True))

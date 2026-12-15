#!/usr/bin/env python3
"""Bounded ink-column assay for the single f16r.10 medial gap; not a classifier."""
from hashlib import sha256
from pathlib import Path
from PIL import Image
import sys
p=Path(sys.argv[1])
assert sha256(p.read_bytes()).hexdigest()=='1a7e9d3d9e6c647d73899317cf21c2967ded0e30517c5020e7c2093f6d99f265'
pix=Image.open(p).convert('L').load()
print('y_min\ty_max_exclusive\tthreshold\tink_runs_with_width7_or_more')
for y,z in [(1189,1245),(1200,1250),(1202,1236)]:
 for t in (95,115,135,155,170):
  a=None; seen=[]
  for x in range(530,951):
   test=x<950 and sum(pix[x,j]<t for j in range(y,z))>=3
   if test and a is None:a=x
   if not test and a is not None:
    if x-a>=7:seen.append(f'{a}-{x-1}')
    a=None
  print(y,z,t,' '.join(seen),sep='\t')

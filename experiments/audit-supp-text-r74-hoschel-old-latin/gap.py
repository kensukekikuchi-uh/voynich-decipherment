#!/usr/bin/env python3
"""Report dark-width sensitivity, not a native word segmentation classifier."""
from hashlib import sha256
from pathlib import Path
from PIL import Image
from sys import argv
fn=Path(argv[1])
assert sha256(fn.read_bytes()).hexdigest()=='81223a0b0aa0a24fe821cf62a9bdf4ac504f222ab3cfcb89fcedd7946bceada0'
p=Image.open(fn).convert('L').load()
print('min_y_inclusive\tmax_y_exclusive\tluma_below\tdark_column_runs_inclusive_min5')
for ay,by in [(534,588),(543,583),(550,585)]:
 for threshold in [100,117,134,151,168]:
    seen=[]
    a=None
    for x in range(1981,2150):
       w=x<2149 and sum(p[x,y]<threshold for y in range(ay,by))>=3
       if w and a is None:a=x
       if not w and a is not None:
          if x-a>=5:seen.append(f'{a}-{x-1}')
          a=None
    print(ay,by,threshold,' '.join(seen),sep='\t')

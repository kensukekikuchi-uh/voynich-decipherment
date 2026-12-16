#!/usr/bin/env python3
import csv,sys
from collections import Counter
from pathlib import Path
a=Path(sys.argv[1])
with (a/'qualifying-sites.tsv').open() as f:r=list(csv.DictReader(f,delimiter='\t'))
print('family\tZL\tIT\tRF\tall_3\tZL_IT\tZL_RF')
for tag,good in [('ol_or','ol'),('aiin_daiin','aiin')]:
    sides={}
    for v in ('ZL','IT','RF'):
        c=Counter((x['left_locus'],x['first'],x['second']) for x in r
                  if x['version']==v and x['currier']=='B' and x['family']==tag
                  and x['separator']=='period' and x['realization']==good)
        sides[v]={k for k,x in c.items() if x==1}
    print(tag,*(len(u) for u in sides.values()),len(set.intersection(*sides.values())),
          len(sides['ZL']&sides['IT']),len(sides['ZL']&sides['RF']),sep='\t')

#!/usr/bin/env python3
import json
import sys
from pathlib import Path
j=json.loads(Path(sys.argv[1]).read_text())
print('edition\tmode\tcomparison\tassigned_P0_loci\tall_groups_readable\tfull_exact\tcontained_exact\tweak_substring\tms_locus_span')
for ed,x in j['editions'].items():
 for mode,z in x['modes'].items():
  for key,t in [('f78r-numbered',z['numbered']),('f78r-ordinal',z['ordinal']),*z['held'].items()]:
   a=[b['locus'] for b in t['rows'] if 'locus' in b]
   print(ed,mode,key,t['assigned'],t['assigned_all_tokens_readable'],*(len(t[c]) for c in ('whole_lines','contains_lines','substring_lines')),a[0]+'..'+a[-1],sep='\t')

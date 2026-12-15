#!/usr/bin/env python3
"""Numerical comparison of frozen, visually read rows and native role nulls."""
import json
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent
data = json.loads((root/'observations.json').read_text())
probes = data['michigan']['mark_held']
rows = data['chicago']['frozen_table_first_rows']
hit = [p['canon']==c['canon'] and p['section']==c['entries'][p['scope']] for p,c in zip(probes,rows)]
swapped = [p['section']==c['entries'][p['scope']] for p,c in zip(probes,rows[::-1])]
wrong_column_values = [[n for k,n in c['entries'].items() if k!=p['scope']] for p,c in zip(probes,rows)]
result = {'mark_cross_witness_exact':sum(hit), 'of':len(probes),
          'wrong_fixed_table_same_column':sum(swapped), 'wrong_fixed_table_same_column_n':len(probes),
          'wrong_gospel_same_observed_row_matches':sum(p['section']==n for p,values in zip(probes,wrong_column_values) for n in values),
          'wrong_gospel_same_observed_row_n':sum(map(len,wrong_column_values)),
          'verified_native_reference_chains':sum(x['role_closure'] for x in data['native'].values()),
          'notes':'Cross-witness only. Wrong controls restricted to fixed read rows, not all writes. Unscorable if second object absent or undefined.'}
f = pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'ZL3b-n.txt'
if f.exists():
    src = f.read_text(encoding='latin1')
    pattern = r'^<f66r\.(\d+),.L0>'
    i = [int(w) for w in re.findall(pattern, src, re.M)]
    result['f66r_visual_group_labels_from_ZL'] = {"words":sum(n<16 for n in i), "single_marks":sum(n>=16 for n in i)}
    lines = re.findall(r'^<f11v\.\d+,.P0>\s*([^\n]+)',src,re.M)
    result['f11v_dd_substring_in_body_lines'] = [j+1 for j,l in enumerate(lines) if 'dd' in l]
print(json.dumps(result,ensure_ascii=False,indent=2))

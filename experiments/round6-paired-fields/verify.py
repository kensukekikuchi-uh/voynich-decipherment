#!/usr/bin/env python3
"""Replay pre-set role comparisons from transparent visual observations, not image OCR."""
import itertools
import json
import math
import pathlib
import re
import sys
ROOT = pathlib.Path(__file__).resolve().parent
obs = json.loads((ROOT/'observations.json').read_text())['regions']
out = {}

def positives(name, train, hold):
    a, b = obs[train], obs[hold]
    cores = {}
    for prop in ('field_ids','unit_slots','quantity_colors','unit_colors','value_check_lunar_equation_minutes'):
        if prop in a and prop in b:
            cores[prop] = {'reference':a[prop], 'held':b[prop], 'exact_positions':sum(x == y for x, y in zip(a[prop], b[prop])), 'n':len(a[prop])}
    options = set(itertools.permutations(b['field_ids']))
    controls = {'fixed_role_order':sum(x == tuple(a['field_ids']) for x in options), 'mechanical_permutations':len(options)}
    assert len(options)==math.factorial(len(a['field_ids']))
    if 'quantity_colors' in a:
        paired = list(zip(b['field_ids'], b['quantity_colors']))
        controls['preserving_color_alone'] = sum(tuple(z[1] for z in p)==tuple(a['quantity_colors']) for p in itertools.permutations(paired))
    if 'keys_ascending' in a:
        for label,x in [('reference',a),('held',b)]:
            cores[label+'_degree_complements'] = [x+y for x,y in zip(x['keys_ascending'],x['keys_descending'])]
        controls['preserves_complement_when_mispairing_three_rows'] = sum(all(x+y==360 for x,y in zip(b['keys_ascending'], perm)) for perm in itertools.permutations(b['keys_descending']))
        controls['three_row_repairings']=math.factorial(len(b['keys_descending']))
    if 'keys' in a:
        cores['annual_held'] = {'reference_years':a['keys'], 'held_years':b['keys'], 'matches_24yr_prediction':b['keys']==[1408,1432,1456], 'reference_day_values':a['days'], 'new_day_values':b['days']}
    out[name]={'paired_rows':3,'role_checks':cores,'mechanical_controls_not_p_values':controls}

positives('supplement_1412','BAV_1412_upper','BAV_1412_hold_lower')
positives('copy_1354','BAV_1354_discovery','BAV_1354_hold_copy')

def diagnostic(z):
    # Geometry required; ruling sufficient only together with independent field boundaries.
    # Accepted unruled alternatives could meet this via consistent visual band boundaries.
    return bool(z['key_lane'] and z['value_lanes'] >= 2 and z['header_band'])

out['all_regions']={r:{'role_eligible':diagnostic(z),**{f:z[f] for f in ('key_lane','value_lanes','header_band','ruled_through_three_rows')}} for r,z in obs.items()}
z=obs['VMS_f49v_initial']
delta=[abs(x-y) for x,y in z['local_recheck_y_pairs_px']]
out['f49v_digit_alignment']={'observed_digit_count':len(z['marginal_decimal_like']), 'digit_row_aligned_deltas_px':delta,'note':'Hand selected mark centroids in f49v-detail crop; approximate, not a dating test.'}
transcript=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'ZL3b-n.txt'
if transcript.exists():
    corpus=transcript.read_text(encoding='latin1')
    count={}
    for f in ('49v','76r','49r'):
        kinds=re.findall(r'^<f'+f+r'\.\d+,.(L0|P0)>',corpus,flags=re.M)
        count[f]={'body_lines':kinds.count('P0'),'detached_marks':kinds.count('L0')}
    out['crosscheck_ZL']=count
print(json.dumps(out,ensure_ascii=False,indent=2))

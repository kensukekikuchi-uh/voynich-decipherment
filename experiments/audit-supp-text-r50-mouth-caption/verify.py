"""Compare the written gates and detailed location table; not an image classifier."""
import csv, hashlib, json, pathlib, sys
from collections import Counter

orig = pathlib.Path(sys.argv[1])
base = orig/'round50-mouth-caption'
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def table(fn):
    with (base / fn).open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))
assert digest(base/'SHA256SUMS') == 'a790adf877e01e48252a746dff0da611505c98a3e42a5217d7ab86c8f19917c5'
sources = {s['filename']:s for s in table('sources.tsv')}
obs = {r['id']:r for r in table('observations.tsv')}
slots = table('slots.tsv')
tally, status = {}, {}
for s in slots:
    k = s['id']
    fn = 'm2-page-full.jpg' if (k,s['zone']) == ('M2','above frame on complete f19r') else obs[k]['input']
    x0,y0,x1,y1 = map(int,s['approx_xyxy'].split(','))
    assert 0 <= x0 < x1 <= int(sources[fn]['width']) and 0 <= y0 < y1 <= int(sources[fn]['height']), s
    status.setdefault(k,[]).append(s['eligibility'])
    tally[k] = dict(sorted(Counter(status[k]).items()))
def classes(r):
    mouth = r['head_at_contact']=='1' and r['lips_around_human']=='1'
    tail = r['seam_free_tail']=='1' and r['head_at_contact']=='0'
    return [k for k,v in [('mouth',mouth),('tail',tail)] if v]
def summarise_slot(vals):
    if 'accepted' in vals: return '1'
    if 'uncertain' in vals: return '?'
    return '0'
for k, row in obs.items():
    if row['strict_name_slot'] == '-': assert k not in status
    else: assert summarise_slot(status[k]) == row['strict_name_slot'], k
result = json.loads((base/'result.json').read_text())
qualifying_by_class = {k:[i for i,r in obs.items() if k in classes(r)] for k in ('mouth','tail')}
assert qualifying_by_class == result['passes_fixed_visual_class']
accepted = [s for s in slots if s['id']=='V1' and s['eligibility']=='accepted']
assert len(accepted) == result['candidate_strict_name_slots'] == 0
held = [r for r in obs.values() if r['role'] in ('held_a','held_b')]
assert [r['input'] for r in held] == result['geometry_held_leaves_reviewed']
assert all(not classes(r) for r in held)
print(json.dumps({
    'visual_coded_rows':len(obs), 'different_coded_image_files':len({r['input'] for r in obs.values()}),
    'detail_slots_checked':len(slots),'detail_slot_status_by_row':tally,
    'raw_named_rasters':len(sources),'auxiliary_tiles':len(table('tiles.tsv')),
    'gate_classes':qualifying_by_class,
    'f79v_counterfactual_force_mouth_but_still_no_slot':len(accepted)==0,
    'f79v_counterfactual_force_tail_but_still_no_slot':len(accepted)==0,
    'held_geometry_reviewed':[r['input'] for r in held],
    'held_geometry_hits_before_any_text_search':sum(bool(classes(r)) for r in held),
    'lexical_registration':result['lexical_registration'],
    'literal_held_attempts': result['literal_held_attempts'],
    'literal_match_rate': result['literal_match_rate'],
},indent=2))

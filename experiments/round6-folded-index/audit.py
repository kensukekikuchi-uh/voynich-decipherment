import json
from pathlib import Path
D=Path(__file__).resolve().parent
a=json.loads((D/'observations.json').read_text())
w=a['wellcome_positive']
sets=[]
for k in ('training_quarter','held_quarter'):
 q=w[k]; e=[v[1] for v in q['exterior']]
 i=[v[1] for s in q['interior_open_routing'] for v in s['rows']]
 assert len(e)==len(i)==3
 sets.append([e,i])
def score(x,y): return sum(s==t for s,t in zip(x,y))
states=w['exterior_to_open_states']
totals={
 'externally_named_physical_record_retrieval': {
  'normal_opening_read_order': [score(e,i) for e,i in sets],
  'reversed_read_order': [score(e,i[::-1]) for e,i in sets],
  'cyclic_shift_1': [score(e,i[1:]+i[:1]) for e,i in sets],
  'use_other_leaf_title': [score(sets[1-j][0],r[1]) for j,r in enumerate(sets)],
  'fixed_slot_denominator_each_quarter':3,
  'distinct_month_rows_in_V_partial_and_R_full':[[len(s['rows']) for s in w[k]['interior_open_routing']] for k in ('training_quarter','held_quarter')],
 },
 'normal_state_exposure_counts': [len(x['visible']) for x in states[:4]],
 'normal_state_union': len(set(s for x in states[:4] for s in x['visible'])),
 'restored_or_alternate_control_tips': [x['visible'] for x in states[4:]],
 'voynich':{
  'exposure_inspectable_leaves':sum(a[k]['first_exterior_compartment_usable'] for k in ('native_q9','native_q14')),
  'isolated_exterior_index_opportunities':sum(a[k]['fold_paired_index_test_eligible'] for k in ('native_q9','native_q14')),
  'lexical_matching_performed':False
 }
}
print(json.dumps(totals,indent=2))

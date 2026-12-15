#!/usr/bin/env python3
from pathlib import Path
import json, collections, itertools, math
P = Path(__file__).resolve().parent
def read(name): return json.loads((P/name).read_text())
def hist(x): return dict(sorted(collections.Counter(x).items()))

geometry=read('band_geometry.json')
theta=geometry['approximate_boundary_theta_deg']
tips=geometry['coarse_star_tip_theta_deg_approximate_overview']
bounds={i+1:(a,(theta[(i+1)%len(theta)]-a)%360) for i,a in enumerate(theta)}
counts=read('f70r1_counts.json')['rows']
other=read('contexts.json')
assert [i for i,_,_ in counts]==list(bounds)
count_by_id={i:(N,N+u) for i,N,u in counts}
def subset_ok(samples, predicate):
 return sum(all(predicate(*q) for q in row) for row in samples)
def reverse_rounds(seq):
 for start in range(len(seq)):
  for step in (+1,-1):
   yield [seq[(start+k*step)%len(seq)] for k in range(4)]
def strict_def(lo,hi): return 1<=lo<=hi<=2
def strict_pos(lo,hi): return lo<=2 and hi>=1
ordered=list(count_by_id.values())
nonempty={i:(lo,hi) for i,(lo,hi) in count_by_id.items() if lo}
nonempty_ordered=list(nonempty.values())
def cap(k): return 1 if k%2 else 2
def width_diag(tips):
 sectors=[]
 for a,b in zip(tips,tips[1:]+[tips[0]]):
  wedge=[i for i,(start,w) in bounds.items() if (start+w/2-a)%360<(b-a)%360]
  sectors.append({'from_deg':a,'to_deg':b,'bay_centers':len(wedge),'nonempty_bay_centers':sum(i in nonempty for i in wedge)})
 return sectors

def code_table_samples(groups):
 s=set()
 for group in groups:
  for n in itertools.product(*(range(lo,hi+1) for lo,hi in group)):
   s.add(''.join(str(cap(x)) for x in n))
 return sorted(s)

source_forms=other['trinity_f039v_reference']['mappings']
transfer=other['trinity_f034v_transfer']['checks']
raw=other['trinity_f033v_raw']
published=read('stolfi_crosscheck.json')
prior_counts=published['printed_nonempty_counts_in_order']
assert len(prior_counts)==len(nonempty_ordered)
prior_placements=[]
for i,s in enumerate(nonempty):
 for d in [1,-1]:
  srs=[nonempty_ordered[(i+j*d)%len(prior_counts)] for j in range(len(prior_counts))]
  k=sum(lo<=x<=hi for x,(lo,hi) in zip(prior_counts,srs))
  prior_placements.append((s,d,k))
# closest marked bay centers on either side of the physical c.308-degree tip.
obvious_anchors=[row for row in prior_placements if row[0] in (48,50) and row[1]==-1]
def pattern_ok(p): return len(p)==4 and set(p)<=set([1,2])
assert all(pattern_ok(x['displayed_rows']) for x in source_forms)
assert all(pattern_ok(x['observed']) for x in transfer)
reference_by_label={'poeple':source_forms[0]['displayed_rows'],'chemin':source_forms[1]['displayed_rows']}
assert set(reference_by_label)=={t['label'] for t in transfer}

obj={
 'positive_known_labels': {
  'named_entries':len(source_forms),
  'correct_further_readable_instances':sum(t['observed']==reference_by_label[t['label']] for t in transfer),
  'unambiguous_unique_box_instances':sum(t['number_of_neighboring_boxes']==1 and t['observed']==reference_by_label[t['label']] for t in transfer),
  'distinct_raw_lanes':len(raw['manual_arch_pairs_read']),
  'manual_raw_count': [2*n+k for n,k in zip(raw['manual_arch_pairs_read'],raw['manual_leftover_points_read'])],
  'derived_parity_distinct_four_rows':[cap(2*n+k) for n,k in zip(raw['manual_arch_pairs_read'],raw['manual_leftover_points_read'])]
 },
 'f70r1': {
  'physical_bays':len(bounds),
  'physically_bounded_groups_of_four_bays':geometry['separate_outline_bounded_four_bay_groups'],
  'unambiguous_nonempty_bays':len(nonempty),
  'no_observed_points_even_in_optional_read':sum(hi==0 for lo,hi in ordered),
  'no_possible_alternation_break':all((lo>0)==(i%2==1) and (hi>0)==(i%2==1) for i,(lo,hi) in enumerate(ordered)),
  'total_definite':sum(lo for lo,hi in ordered),
  'total_definite_plus_optional':sum(hi for lo,hi in ordered),
  'per_bay_definite_count_histogram':hist(lo for lo,hi in ordered),
  'per_bay_high_count_histogram':hist(hi for lo,hi in ordered),
  'bays_with_four_possible_nonempty_radial_levels_upper_candidates':[i for i,(lo,hi) in count_by_id.items() if hi>=4],
  'bays_with_four_definite_nonempty_radial_levels':sum(lo>=4 for lo,hi in ordered),
  'continuous_adjacent_bays_no_free_delete_four_count_pos':subset_ok(reverse_rounds(ordered),strict_pos),
  'continuous_adjacent_bays_no_free_delete_orientations_and_starts':2*len(ordered),
  'diagnostic_to_quantify_unsupported_skip_blank_operation':{
   'consecutive_nonempty_bay_offsets_including_both_directions':2*len(nonempty_ordered),
   'passes_with_1_or_2_certainly_all_four':subset_ok(reverse_rounds(nonempty_ordered),strict_def),
   'passes_with_1_or_2_knowable_all_four':subset_ok(reverse_rounds(nonempty_ordered),strict_pos),
   'raw_parity_passes_by_construction':2*len(nonempty_ordered),
   'raw_parity_distinct_codes_using_definite_counts_only':code_table_samples(reverse_rounds([(lo,lo) for lo,hi in nonempty_ordered])),
   'raw_parity_distinct_codes_any_admitted_ambiguities':code_table_samples(reverse_rounds(nonempty_ordered)),
   'nonempty_bays_excluded_when_using_maximum_nonoverlap_four_chunks':len(nonempty_ordered)%4
  },
  'coarse_tip_wedges_not_physically_closed':width_diag(tips)
 },
 'held_f68v1': {
  'geometry_native_strict_selected_wedges':16,
  'plain_dot_groups': other['f68v1_held_out']['isolated_definite_plain_dot_groups'],
  'astral_star_counts_in_order':other['f68v1_held_out']['star_center_counts'],
  'total_large_stars':sum(other['f68v1_held_out']['star_center_counts']),
  'stars_over_upper_cardinality_of_8':sum(v>8 for v in other['f68v1_held_out']['star_center_counts']),
  'suitable_four_ruled_or_clearly_spaced_levels':other['f68v1_held_out']['groups_with_four_ruled_or_clearly_spaced_levels']
 },
 'negative_Trinity_f029v_Sortes':{
  'wheels':len(other['trinity_f029v_non_geomancy']['wheel_panel_counts']),
  'wheel_wedges':other['trinity_f029v_non_geomancy']['wheel_panel_counts'],
  'physically_distinct_four_tier_groups':other['trinity_f029v_non_geomancy']['four_tier_physically_distinct_marker_groups']
 },
 'postcount_same_leaf_published_consistency_check':{
  'submitted_nonblank_values':len(prior_counts),
  'sum_printed_list':sum(prior_counts),
  'sum_printed_list_with_uncertainty_implied_by_text':[sum(prior_counts)-published['printed_uncertainty_in_sum_minus_plus'][0],sum(prior_counts)+published['printed_uncertainty_in_sum_minus_plus'][1]],
  'prose_total':published['prose_most_likely_total'],
  'one_extra_per_nonempty_bay_equals_prose_total':sum(prior_counts)+len(prior_counts)==published['prose_most_likely_total'],
  'the_two_physically_adjoining_candidate_start_positions_counterclockwise':obvious_anchors,
  'best_fit_among_all_offsets_reversal_diagnostic_matches':max(row[2] for row in prior_placements),
  'best_fit_among_all_offsets_reversal_some_inspection_coordinate_ids':[{ 'starting_bay': i, 'step':d, 'matching_intervals':k } for i,d,k in prior_placements if k==max(row[2] for row in prior_placements)][:5]
 }
}
print(json.dumps(obj,ensure_ascii=False,indent=2))

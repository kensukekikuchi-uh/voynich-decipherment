#!/usr/bin/env python3
# Numeric summary of independently specified geometry and recorded visible source data.
import json, math, statistics
from pathlib import Path
P=Path(__file__).resolve().parent
d=json.loads((P/'measurements.json').read_text())
g=json.loads((P/'native_bay_boundaries.json').read_text())
th=g['approximate_boundary_theta_deg']
def R(q):return round(q,6)
def circular_fit(ph):
 n=len(ph); h=360/n
 y=[a-i*h for i,a in enumerate(ph)]
 mu=statistics.mean(y)
 med=(max(y)+min(y))/2
 r=[a-mu for a in y]
 wr=[(ph[(i+1)%n]-a)%360 for i,a in enumerate(ph)]
 return {'n':n,'unit_deg':R(h),'half_step_deg':R(h/2),'min_width':R(min(wr)),'max_width':R(max(wr)),
         'width_cv':R(statistics.pstdev(wr)/h),'rms_phase_deg':R(math.sqrt(statistics.mean(a*a for a in r))),
         'max_ls_phase_deg':R(max(map(abs,r))),'count_above_half_step_ls':sum(abs(a)>h/2 for a in r),
         'best_minimax_residual_with_no_free_scale_deg':R(max(abs(a-med) for a in y))}
def shift(p,dx,dy,r):
 # Treat angular picks as lying on a nominal radius; sensitivity models, not physical position estimates.
 values=[]
 for x in p:
  q=math.radians(x-90)
  v=(math.degrees(math.atan2(r*math.sin(q)-dy,r*math.cos(q)-dx))+90)%360
  values.append(v+360*round((x-v)/360))
 return values
a=d['ash370'];l,h=a['september_month_edge_x'];n=a['september_numerals'][-1];pitch=(h-l)/n
expected=[l+(i-.5)*pitch for i in range(2,n+1,2)]
res=[x-y for x,y in zip(a['september_dark_bar_centers_x'],expected)]
assert len(res)==len(expected)==15
calibration={
 'n_named_day_slots':n,'visible_painted_intervals':len(res),'inferred_uncolored_intentionally_allocated_intervals':n-len(res),
 'pitch_review_pixels':R(pitch),'phase_fitted':False,
 'rms_dark_center_deviation_in_single_day_units':R(math.sqrt(statistics.mean(q*q for q in res))/pitch),
 'max_dark_center_deviation_in_single_day_units':R(max(map(abs,res))/pitch),
 'decade_boundary_deviation_in_units':[R((x-l-pitch*i)/pitch) for i,x in zip(a['september_numerals'],a['september_decade_divider_x']+[h])],
 'second_month_complete':False
}
sensitivity={}
for bound in [3,6,9,12,18,24]:
 b=[]
 for dx in range(-bound,bound+1,3):
  for dy in range(-bound,bound+1,3):
   if math.hypot(dx,dy) <= bound:
    for r in [250,270,300]:
     z=circular_fit(shift(th,dx,dy,r))['best_minimax_residual_with_no_free_scale_deg']
     b.append((z,dx,dy,r))
 sensitivity[bound]={'n_fits':len(b),'best_minimax_residual_deg':min(b)[0],'over_half_step_even_at_best':min(b)[0]>180/len(th),'most_favorable_illustrative_origin_and_nominal_r':min(b)[1:]}
out={
 'source_September_date_scale':calibration,
 'source_requested_exact_29_on_58_moon_scale_observed':False,
 'f70r1':{'all_observed_bays':circular_fit(th),'phase_only_skip_half_of_visible_bay_edges':{'first_parity':circular_fit(th[::2]),'second_parity':circular_fit(th[1::2])},
           'hypothetical_shift_of_origin_radius_px':sensitivity,
           'per_bay_registered_external_index_observed':False},
 'holdout_f85r2':{'outer_band_sections_from_visible_cuts':d['ms408_f85r2']['count_of_outer_tectonic_band_segments'],
                   'discrete_one_per_point_bounded_slots':0,'per_slot_registration_test_possible':False},
 'interpretation':'Visible allocated blank slots can be counted in a period date ring, but no transfer of operational scale registration to VMS. Geometry-only best-case phases cannot manufacture cross-ring co-reference.'
}
print(json.dumps(out,indent=2))

#!/usr/bin/env python3
import json
import pathlib
p = pathlib.Path(__file__).resolve().parent
v = json.loads((p/'predictions.json').read_text())
o = json.loads((p/'OBSERVATIONS.json').read_text())
a=o['peterhouse_f7r']
d=o['peterhouse_f13v']['fixed_daily_tabular_values']
match = lambda strategy: [i for i in ('2','3') if d[i]==v[strategy][i]]
result = {
    'annual_prior_and_anchor_verified':a['year1_prior']==v['old_annual'] and a['year4_written']==v['four_year_anchor'],
    'annual_compact_extra_digits_exact':sum(x==y for x,y in zip(a['inserted_physically_read'],v['predicted_last_added_place'])),
    'annual_compact_extra_digits_n':3,
    'annual_precision_difference_in_ninths_before_extra':v['anchor_minus_old_prediction_in_ninths'],
    'daily_unseen_rows_exact':{'multiply_written_daily':match('daily_panel_predictions_repeat_quoted_day_1'),
                               'fresh_round_from_year':match('daily_panel_predictions_multiply_rounded_year_then_round'),
                               'fresh_truncate_from_year':match('daily_panel_predictions_multiply_rounded_year_then_truncate')},
    'visible_noncancelled_f13v_last_two_radix_mismatches':2,
    'matched_native_with_verified_replacement_and_predictor':sum(q['replacement_verified'] and q['role_or_math_known'] for q in o['native'].values()),
    'native_correction_surface_not_global_evidence':True
}
print(json.dumps(result,indent=2))

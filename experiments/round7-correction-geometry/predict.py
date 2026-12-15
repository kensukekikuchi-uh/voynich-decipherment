#!/usr/bin/env python3
"""Compute the fixed sexagesimal hypotheses; do not infer anything from a visual pattern alone."""
from fractions import Fraction as F
import json

BASE=60
old_year=[0,26,26,56,20,0,0,1,44]
anchor_four=[1,45,47,45,20,0,0,6,57]
published_day1=[0,0,4,20,41,17,12,26,37]
seed_year=[0,26,26,56,20]

def unpack(seq):
    assert all(0<=i<60 for i in seq)
    return sum(F(i,BASE**j) for j,i in enumerate(seq,1))

def pack(q, places, rounding=False):
    whole=q.numerator//q.denominator
    q-=whole
    n,d=(q*BASE**places).as_integer_ratio()
    raw=(2*n+d)//(2*d) if rounding else n//d
    whole+=raw//BASE**places
    raw%=BASE**places
    out=[0]*places
    for i in reversed(range(places)):
        raw,out[i]=divmod(raw,BASE)
    if whole:
        raise ValueError('Result needs a nonzero degree/integer field')
    return out

af=unpack(anchor_four)/4
ref=unpack(old_year)
g=unpack(published_day1)
ideal_daily=unpack(seed_year)/F(1461,4)
out = {
 'old_annual':old_year,
 'four_year_anchor':anchor_four,
 'old_annual_times_four':pack(ref*4,9),
 'anchor_minus_old_prediction_in_ninths':int((unpack(anchor_four)-ref*4)*BASE**9),
 'exact_late_digits_by_year':{
   n:pack(af*n,10) for n in (1,2,3,4)
 },
 'predicted_last_added_place': [pack(af*n,10)[-1] for n in (1,2,3)],
 'daily_fixed_1':published_day1,
 'daily_panel_predictions_repeat_quoted_day_1':{
     n:pack(g*n,9) for n in (2,3)
 },
 'daily_panel_predictions_multiply_rounded_year_then_round':{
     n:pack(ideal_daily*n,9,rounding=True) for n in (1,2,3)
 },
 'daily_panel_predictions_multiply_rounded_year_then_truncate':{
     n:pack(ideal_daily*n,9) for n in (1,2,3)
 }
}
print(json.dumps(out,indent=2))

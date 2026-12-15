"""Secondary checks for locked lunar experiment observation counts.
No re-reading of a photo is implied by this verification.
"""
import json
import math
from pathlib import Path
import re

here=Path(__file__).resolve().parent
R=json.loads((here/"result.json").read_text())
G=json.loads((here/"observations.json").read_text())
S=(here/"images.tsv").read_text().splitlines()
assert len(S)==10 and all(len(l.split("\t"))==6 for l in S)
for line in S[1:]:
    ident, folio, sha, w, h, uri = line.split("\t")
    assert re.fullmatch("[0-9a-f]{64}", sha) and int(w)>0 and int(h)>0
    assert uri.startswith("https://")
phase=G["walters4r"]["phase_discs"]
w8=G["walters8v"]["corner_discs"]
assert len(phase)==7 and sum(w[3]=="Luna" for w in phase)==1
assert [p[3] for p in phase]==["Monoides","Diatomos","Amphicirtos","Luna","Amphicirtos","Diatomos","Monoides"]
assert len(w8)==4 and [w[2] for w in w8]==["Luna"]*4
assert G["walters9r"]["source"]=="Walters9r"
disc=G["f67r2_relative_discs"]
assert [w[3]for w in disc["list"]].count("red")==6
assert [w[3]for w in disc["list"]].count("pale")==6
cx,cy=disc["center_yale_px"]
ang=[math.degrees(math.atan2(x-cx,cy-y))%360 for _,x,y,_ in disc["list"]]
assert ang == sorted(ang)
assert set(R)=={"IT","ZL"}
for ed in R:
    assert set(R[ed])=={"strict","split","join"}
    for x in R[ed].values():
        assert len(x["literal_pairs_min4"])==3 and all(v==[]for v in x["literal_pairs_min4"].values())
        assert x["exact_shape_eligibility_count_discovery"]==2
        assert not x["literal_two_common_no_size_cut"] and not x["literal_three_common_no_size_cut"]
        assert not x["counterfactual_three_filter_results"] and not x["counterfactual_two_filter_results"]
        s=x["small_faces_upper_bound"]
        assert s["max_observed_single_word_slots_min4"]==1
        assert s["max_even_if_every_uncertain_slot_conceals_same_word"] == len(s["loci_uncertain"])+1
        assert s["loci_including_border_and_unlocalized"]==12
assert [R[ed]["strict"]["small_faces_upper_bound"]["max_even_if_every_uncertain_slot_conceals_same_word"] for ed in ("ZL","IT")]==[4,1]
assert len([x for x in G["native"]if x["sw"]=="accepted_discovery"])==2
print("OK: controlled locations, paired overlap and strict / sensitivity bounds")

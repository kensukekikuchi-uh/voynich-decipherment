#!/usr/bin/env python3
import json, sys
from pathlib import Path
ref, ind = [json.loads(Path(p).read_bytes()) for p in sys.argv[1:3]]
for k, w in ref['transcription_and_patterns']['witnesses'].items():
    v=ind['transcription'][k]
    assert w['first_six']==v['dots'][:6]==v['dots_commas'][:6], k
    assert w['next_word']==v['dots'][6] and w['paragraph_encoding']==v['paragraph_starts'], k
    assert w['matched']==v['six_surface_equal'], k
    case=ref['transcription_and_patterns']['test_by_transcription'][k]
    for a,b,c in [('honor_marks_at_3_to_6','visible','3456'),('read_all_o','visible','none'),('honor_marks_ignore_vowels','omit_nonconsonants','3456')]:
        x,y=case[a],ind['mask_grid'][k][b][c]
        assert x['unmapped']==[j for j,g in enumerate(y['each'],1) if g is None], (k,a)
        assert x['available']==[g or [] for g in y['each']], (k,a)
        if not x['unmapped']:
            assert x['alignment_counts_out_of_720']==y['derangement_histogram'], (k,a)
print("OK: six witnesses, paragraph markers, boundaries, 18 old order checks")
for name, prior in [('current','WW'),('old','WW2016')]:
    w=ind[name];r=ref[prior]
    assert r['rows']==w['dictionary_rows'] and w['suffix_rows']==r['tested_suffix_rows']
    for form, rr in r['published_forms'].items():
        mapping={'regular':'plain','extra_allowed':'derived','extra_join_only':'key_ignored'}
        expected=[mapping[row[0]] for row in rr]
        assert sorted(expected)==sorted(q['class_'] for q in w['support'][form])
    if name=='current':
        counts=[[r[k][i]['forms'] for k in ('regular','with_allowed','disregarding_target_key')] for i in range(6)]
        assert counts==w['distinct_by_slot_plain_allowed_relaxed']
print("OK: two Whitaker snapshots, six forms' admission, all six distinct type counts")
for k,a in ref['UD'].items():
    b=ind['ud'][k]
    assert a['integer_ids']==b['N'] and a['longest_adjacent_ordered_subsequence']==b['ordered_adjacent_max']
    assert a['authored_tokens']==list(b['actual_exact'][t] for t in ('adparare','fervidus','patratitare','sali','opportuno','pisello'))
    assert [a['at_each_position'][i-1]['tokens'] for i in range(1,7)]==[b['accepted_slot_counts'].get(str(i),0) for i in range(1,7)]
print("OK: UD form counts, ten-file denominator, adjacent maxima")
p=ref['anonymous_clips']
assert p['order']==ind['suffix_visual_controls']['loc']
for c in ind['suffix_visual_controls']['version_terminal_i'].values():
    assert p['four_versions_ending_count']==''.join(map(str,c))
print("OK: 14 control locations and four-transcription reference short-slant counts; no new visual vote")
g=ind['mask_grid']['public']['visible']
assert len(g)==16 and all(sum(v['derangement_histogram'].values())==720 for v in g.values())
assert [k for k,v in g.items() if v['complete_orders']]==['3456']
assert g['3456']['complete_orders']==[[1,2,3,4,5,6]]
assert g['none']['ordered']==2
assert ind['mask_grid']['F']['visible']['3456']['ordered']==5
assert ind['mask_grid']['F']['omit_nonconsonants']['3456']['ordered']==6
assert ind['mask_grid']['RF1b-e.txt']['visible']['3456']['unknown']==[4,5,6]
assert all(r['complete_orders']==[[1,2,3,4,5,6]] for r in ind['substitution_control'].values())
print("OK: 16 masks, F/RF sensitivity, same ordered-only outcome with two alternate selected last words")

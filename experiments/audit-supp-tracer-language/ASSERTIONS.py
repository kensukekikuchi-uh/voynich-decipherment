"""Explicit comparisons against byte-verified R46 outputs (not required for raw recheck)."""
from pathlib import Path
import sys,json,hashlib
P=Path(sys.argv[1]);Q=Path(sys.argv[2])
d=json.loads(Q.read_text())
assert hashlib.sha256((P/'SHA256SUMS').read_bytes()).hexdigest()=='3d437767e7a6e0bfa70036010898f3608164a9e0a2c402bfcd9233dfa31be890'
def old(n):return json.loads((P/n).read_text())
src=old('source_counts.json')['report']
for name,infos in d['fingerprint'].items():
    assert infos['literal_token_56_loci']==0
    actual=infos['comparison']
    for mode,old_mode in [('literal','literal'),('brackets','source'),('gap_only_minus','no_picture_join'),('brace_retained','brace_contents')]:
        want=src[name+'-'+old_mode]
        have=actual[mode]['summary']
        assert (have['pilot'],have['hold'],have['other10'])==(want['pilot'],want['hold'],want['untouched'])
assert (d['web']['faces'],d['web']['leaves'],d['web']['rows'],d['web']['groups'])==(12,11,73,765)
assert d['web']['decimal']==[['f26r#2',2,'138'],['f100r#1',6,'168']]
assert d['web']['marker_slots']=={'correct':8,'opportunities':8}
m=old('markers.json')['envelope']
for bib,dd in d['P2'].items():
    for scope,z in dd.items():
        for join in ['join','split']:
            k=f"{bib}:P0:{'without_demo_leaves' if scope=='exclude_demo_leaves' else 'full'}:{join}"
            w=m[k]['exact']['ALL'];a=z['original_'+join]
            assert [a[x]for x in ('markers','edge','one_word','wordgroups','edge_wordgroups')]==[w[x]for x in ('hits','edge','slack','groups','all_edge_groups')]
            corr=z['both_'+join]
            assert (corr['edge']-a['edge'],corr['markers']-a['markers'])==((1,1) if bib=='ZL' else (0,0))
g=d['P2_geometry']['total'];phase=old('phase.json')
assert {k:g[k]for k in ('same_first','same_edge','near_edge','near_all','near_edge_upper','near_all_upper','stars','mapped')}==dict(same_first=1,same_edge=3,near_edge=14,near_all=36,near_edge_upper=14,near_all_upper=38,stars=106,mapped=103)
assert abs(d['P2_geometry']['exact_phase_upper_tail']-phase['rotations']['near_edges']['p_ge'])<1e-9
pr=old('reversal.json')
for k,v in d['P3'].items():
    for kind,q in v.items():
        want=pr[f'{k}:P:{kind}']
        assert (q['lines'],q['panels'])==(want['rows'],want['pages'])
        for mode,k2 in [('stream','continuous'),('row','reset_row'),('word','reset_token'),('row_with_spaces','reset_row_space')]:
            have=q['values'][mode]
            assert abs(have['conditional_drop']-want[k2]['first_drop'])<1e-8
            assert have['H0_drop']==want[k2]['zero_drop']==0
cb=old('codes.json')
for subset,key in [("(False, False, False)","literal-all-strict"),("(False, True, False)","literal-clean-strict"),("(True, True, False)","adjacent-clean-strict"),("(True, True, True)","adjacent-clean-lower")]:
    have=d['codebook'][subset];want=cb[key]
    assert [have[k]for k in ('equal_rows','equal_positions','equal_types','colliding_types','min_changes','cross_leaf_unique_total','cross_leaf_equal')]==[want['fit'][k]for k in ('rows','positions','types','ambiguous','minimum_changed_positions')]+[want['fit']['cross_leaf'][k]for k in ('other_leaves_unique','predict_correct')]
    assert [have['transfer_counts'][k] for k in ('tested','groups','known_groups','loose','strict')]==[want['transfer']['counts'][k] for k in ('lines','input_groups','constrained_groups','pass_ignore_repeat','pass_repetition')]
    assert have['transfer_joint']==want['transfer']['joint_on_passers']['consistent']
    assert [have['public_key'][k] for k in ('known_rows','known_groups','strict','strict_with_constraint')]==[want['printed_key']['counts'][k] for k in ('has_constraint','constrained_groups','pass_repetition','pass_repetition_with_constraint')]
    assert have['public_key_joint']==want['printed_key']['joint_on_passers']['consistent']
print('Verified R46 matrix, P2 (plus one ZL marker), P3, and four exact published codebook scopes.')

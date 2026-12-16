"""Compare frozen outputs and the independent second implementation."""
import json,sys
old,new=map(lambda p:json.load(open(p)),sys.argv[1:3])
for t,v in old['transcript'].items():
    s=new[t]
    assert v['lines']==s['line_records'],t
    for mode in ('strong','split'):
        r=s['readings'][mode]
        a=v[mode]
        assert a['byclass']==r['stats'],(t,mode,'class')
        assert a['same_tag']==r['same_rows']
        assert a['same_face']==r['same_faces']
        assert sum(a['label_fields'].values())==r['labels_rows_tokens'][1]
        assert all([h for h in aa if h[1].startswith('L')]==r['labelhits'][w] for w,aa in a['hits'].items())
    for mode in ('strong','split','joined'):
        r=s['readings'][mode]
        a=old['extra']['edge_exploratory'][t][mode]
        assert [a['edge'],a['start'],a['end'],a['n']]==r['lol_edge_start_end_n']
        assert abs(a['controls']['3latin']['expected_edges']-r['edge_controls']['3'][0])<1e-5
    for f in ('f83r','f37r'):
        q=s['anchors'][f]
        r=v['anchor'][f]['comparisons']['plus_signs']
        assert q['whole_stream_equal']==r['stream_equal']
        assert q['mismatch_after_three_local_recodings']==r['corresponding_mismatches']
for t,v in old['WW'].items():
    z=new['WW'][t]
    for aa,bb in zip(v['compatibility'].values(),z['candidate_policy']):
        assert {k:a[1:] for k,a in aa['pairs'].items()}==bb['pair_rows']
        assert all(aa[k]['spellings']==bb['spellings'][k] and aa[k]['records']==bb['row_counts'][k] for k in ('lol','lain'))
    assert {k:list(v) for k,v in v['neuter_cells'].items()}==z['same_neuter_ending']
assert old['extra']['f72v3_angle']==new['ring_positions']
print('Six readings and the two Whitaker tables, both binding locations, edges, and ring sector agree.')

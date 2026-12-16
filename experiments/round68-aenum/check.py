"""Frozen claims audited below are observations in these files, not truths about the manuscript's meaning."""
import json
from pathlib import Path
r=json.loads(Path('results.json').read_text())
s=r['transcript']
for k,v in s.items():
    for w in ('strong','split'):
        h=v[w]['hits']
        assert [t for t,b,i,l,r in h['lol'] if b.startswith('L')] in [['f75v.51'],['f75v.L2.2']]
        assert not [0 for t,b,i,l,r in h['lain'] if b.startswith('L')]
    assert v['strong']['same_tag']==[]
    assert v['anchor']['f83r']['positions_lol']==[8]
    assert v['anchor']['f37r']['comparisons']['plus_signs']['stream_equal']
    assert list(r['extra']['edge_exploratory'][k]['strong']['f116r'].values())==[['okeey','lain','okeey']]
for k,v in r['WW'].items():
    assert [len(u['pairs']) for u in v['compatibility'].values()]==[40,12,11]
    assert len(v['neuter_cells'])==12
    assert not v['targets']['aegrellam']
for a,b in [('aenum','meum'),('aeno','meo')]:
    c=r['form_compatibility']
    assert c[a]==c[b] and c[a]['no_doubled_no_a_M_case_end']
assert r['form_compatibility']['annum']['no_a_M_case_end']==[]
assert r['extra']['edge_exploratory']['m47fixzl.txt']['strong']['edge']==17
print('Checked',len(s),'readings and',len(r['WW']),'dictionary tables.')


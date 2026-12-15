from pathlib import Path
import json,hashlib
here=Path(__file__).resolve().parent
def obj(k):return json.loads((here/(k+'.json')).read_text())
def verify():
    p=obj("packet")
    m=p['packet']
    assert m['heatmap_cells_matched']==100
    assert m['n_tokens']==50 and m['n_rows']==m['n_daiin']==9
    assert m['within']['n_edges']==41 and not m['within']['after_daiin']
    assert m['between']['after_daiin']==m['shown']['after_daiin'] and sum(v for k,v in m['shown']['after_daiin'])==8
    assert m['visible_crossings']==[[4, 'f89r', 'f1r', 'daiin', 'fachys']]
    for pos in range(len(m['top'])):
        for j,v in enumerate(m['shown']['matrix'][pos]):
            assert v==m['within']['matrix'][pos][j]+m['between']['matrix'][pos][j]
    for ed,b in p['results'].items():
        for row in b['rows']:
            assert row['occurrences']['unspaced_wildcard']['n_anywhere']==0
            assert row['control']['occurrences']['split']['target']
    e=obj('endings');assert len(e['held'])==20 and not set(e['held'])&{'f107r','f107v','f116r'}
    for ed,b in e['editions'].items():
        h=b['held']
        assert h['n_stars']==284 and h['needed']==264 and h['aligned']==19
        assert h['min_missing_all_loci']==sum(max(0,x['needed']-x['capacity_all_loci'])for x in b['tables'][:-1])>0
        assert (h['high']['n'],h['high']['hard_end'],h['high']['soft_end'])==(133,0,4)
        assert h['insert_positive']==133 and h['move_to_start_retained_hard']==0
        assert b['f107r']['all_counts']['hard_end']==0
        for z in b['tables']:
            assert z['high']['n']==len(z['high_loci'])
            assert z['high']['hard_end']==sum(x['hard']for x in z['high_loci'])
            assert z['high']['soft_end']==sum(x['soft']for x in z['high_loci'])
        if ed in ['IT','ZL']:
            assert h['first_clear_short_miss'][0]=='f103r' and h['first_clear_short_miss'][1]['n']==4
    for b,y in obj('companion').items():
        assert y['n_endings']==0 and y['n_nonempty']==y['known_insertion_checks']
        assert all(q['index']<q['n_words'] for q in y['occurrences'])
    print('OK: matrix, manuscript controls, conditional bounds and Arabic counts.')
if __name__=='__main__':verify()

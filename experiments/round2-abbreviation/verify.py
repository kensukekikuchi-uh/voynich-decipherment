"""Check aggregate calculations with no external dependencies or data. Full check: --inputs DIR."""
from prepare import *
from collections import Counter
import math,sys
def equal(a,b):assert math.isclose(a,b,abs_tol=1.e-8),(a,b)
def main():
    r=json.loads((HERE/'entropy.json').read_text());a=json.loads((HERE/'audit.json').read_text());f=json.loads((HERE/'frames.json').read_text());g=getgroups()
    assert r['n_bootstrap']==2000 and len(r['controls'])==7
    for name,rec in r['controls'].items():
        for label in ['expanded','mark','omit']:
            d=rec[label];assert d['word_pairs']==d['words']-d['lines'] and d['pairs']==d['glyphs']-d['lines']
            assert d['words']==rec['expanded']['words']
            if label!='expanded':
                equal(d['H2']-rec['expanded']['H2'],d['H2_minus_expanded'])
                assert d['H2_minus_expanded_boot95'][0]>0
        for k,z in rec['matched'].items():
            assert len({z[s]['glyphs']for s in ['mark','omit','expanded','VM']})==1
    v=r['benchmarks'];equal(v['singleton']['H2'],2.1757025756959036);equal(v['P0_grouped']['H2'],2.3855216633596186)
    c=a['clean_F120'];equal(c['mark']['H2'],3.4322132082225947);equal(c['expanded']['H2'],3.355292006633796)
    assert [c['changed'],c['mark']['words'],c['mark']['word_equal'],c['mark']['word_pairs']]==[497,6836,3,5360]
    assert c['matched']['VM']['glyphs']==c['matched']['mark']['glyphs']==8647
    assert f['audit']['Q20']['aligned_single_star']==243 and f['audit']['Q20']['star_annotations']==322
    for k,m in [('Q20',124),('F120',85),('Add9308',116)]:
        assert f['primary'][k]['test']['sections']==m
        for t,info in f['primary'][k]['models'].items():
            sc=info['test']
            assert sc['test_n']==m and len(sc['hit_keys'])==sc['hits'] and sc['hits']==sum(x[1]for x in sc['by_group'].values())
            equal(sc['expected'],sum(x[2]for x in sc['by_group'].values()))
            assert 0<=sc['p']<=sc['holm18']<=1
    for k,b in a['alternative_readings']['sets'].items():
        assert b['overlap']['test']['sections']==124
        for cond in ['overlap','all']:
            y=b[cond]['models']
            assert y['start.pair']['max_observed']['count']==1
            assert y['end.pair']['max_observed']['count']==2
    assert a['line_first']['Q20']['test']['hits']==58 and a['line_first']['otherB']['test']['hits']==52
    print('Summaries, counts, formula selection, held-out comparisons: OK.')
    if '--inputs' in sys.argv:
        from fetch import verify,IVTFF
        from frames import vms,assign
        from audit import alternate,recseq
        D=Path(sys.argv[sys.argv.index('--inputs')+1]);verify(D)
        for k,v in IVTFF.items():check(D/k,v)
        groups,info,ex=vms(D/'ZL3b-n.txt');fit,test,s=assign(groups['Q20'],'Q20')
        y=[r for r in test if len(r.words)>=15 and all(r.words[:5])]
        pairs=Counter((u,v)for r in y for u,v in zip(r.words[:4],r.words[1:5]))
        assert len(y)==121 and sum(pairs.values())==484 and len(pairs)==483
        starts=Counter(k for r in y for k in set(zip(r.words[:4],r.words[1:5])))
        assert max(starts.values())==1
        for r in y:
            s=''.join(w or '?'for w in r.words)
            if len(s)<60:continue
            for k in (4,8):
                brute=Counter(chunk for i in range(20,len(s)-39) for chunk in {s[j:j+k]for j in range(i,i+21-k)if '?'not in s[j:j+k]})
                assert recseq(r,k,False)[1]==brute
        print('Pinned source hashes, exact pair counts, naive vs optimized character windows: OK.')
if __name__=='__main__':main()

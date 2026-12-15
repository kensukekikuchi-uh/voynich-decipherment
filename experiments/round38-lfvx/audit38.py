from norm2 import *
from compare38 import lexical
def js(k):return json.loads(Path(k+'.json').read_text())
def verify_arc():
    x=js('arc');obs=js('votes-arcs')
    assert x['sha']=='9843349ae69801caf5779d0b7b130f2e089d83d937a5426ae63c864f31037f6f'
    marked=[v[3]for v in x['cells']]
    assert len(marked)==16
    test=[j for j,r in enumerate(marked)if r=='?'];assert test==[4,7]
    ncontrol=len(marked)-len(test);assert ncontrol==14
    votes={k:v['votes']for k,v in obs.items()}
    assert len(votes)==2 and all(len(v)==len(marked) and set(v)<=set('SM?')for v in votes.values())
    hits={k:sum(v[j]==label for j,label in enumerate(marked)if j not in test)for k,v in votes.items()}
    ans={}
    for j in test:
        pred=[v[j]for k,v in votes.items()if hits[k]>=12]
        ans[j+1]=pred[0]if len(pred)==2 and len(set(pred))==1 else '?'
    return dict(hits=hits,controls=ncontrol,targets=ans)
def main():
    constraints=js('checks');fast=js('fast');groups=js('groups');cmp=js('compare')
    a=js('known');sy=js('symmetry')
    assert len(constraints['trials'])==64
    assert all(v['positive']['passed']for v in constraints['trials'].values())
    ext={s.split()[0]:json.loads(s.split(' ',1)[1])for s in Path('lfv-crosscheck-output.txt').read_text().splitlines()}
    scorecard={}
    for mode,tag in [('primary','conditioned_excluded'),('overlap','no_required_exclusion')]:
        assert set(fast[mode])==set(groups[mode])==set(ext)==set(constraints['not_excluded'][mode])
        for opt,t in fast[mode].items():
            check=ext[opt][tag];r=groups[mode][opt]
            assert t['solutions_sha256']==r['sha256']==check['sha256_of_json_dumps']
            assert t['passed_additive']==r['additive']==check['linear_ok']
            assert t['passed_all']==r['n']==check['solutions']
            assert t['excluded_always']==r['always_excluded']==check['necessarily_excluded']
        assert all(fast[mode][k]['passed_all']==(3780 if k=='bbfjj'else 0)for k in fast[mode])
        for k,y in constraints['trials'].items():
            if k not in fast[mode]:assert y[mode]['fail']
    for k in ['primary','overlap']:
        r=groups[k]['bbfjj'];assert r['sha256']==groups['postdiction_bbfjj']['sha256']
        assert len(r['always_included'])+len(r['ambiguous_excluded'])+len(r['always_excluded'])==247
        assert all(w in r['always_included']for w in ('qokedy','qokeedy','qokeeedy','qokchdy'))
    for code in grid:
        z=lexical(parse('ZL',code))
        mismatch={k:{'seen':v,'target':S['qfreq'][k]}for k,v in z['counts'].items()if k.startswith('qok') and S['qfreq'][k]!=v}
        n=fast['primary'].get(code,{}).get('passed_all',0)
        scorecard[code]=dict(aggregate_fits=n,failed_frequent_forms=mismatch,conditional_joint_count=n if not mismatch else 0)
    assert all(v['conditional_joint_count']==0 for v in scorecard.values())
    d=scorecard['bbfjj']['failed_frequent_forms']
    assert d=={'qokedy':{'seen':[277,63],'target':[276,63]}}
    z=parse('ZL','bbfjb');r=parse('ZL','bbfjj')
    assert [(k,z[k].count('qokedy'),r[k].count('qokedy')) for k in z if z[k].count('qokedy')!=r[k].count('qokedy')]==[('f78v.10',1,2)]
    assert [(k,z[k][-1],r[k][-1])for k in z if z[k]and r[k]and z[k][-1].startswith('qok')!=r[k][-1].startswith('qok')]==[('f83v.17','y','qokay')]
    assert a['nperm']==sy['proxy']['perm']==5040
    assert all(x['better']==0 and x['ties']==1 for x in a['readers'])
    return dict(scored_arcs=verify_arc(),survival_aggregate_only=[k for k,v in scorecard.items()if v['aggregate_fits']],
          survival_aggregate_and_frequent=[k for k,v in scorecard.items()if v['conditional_joint_count']],
          issued_10_row_all_equal=[k for k,r in cmp['grid_matches'].items()if len(r)==10],scores=scorecard)
if __name__=='__main__':print(json.dumps(main(),indent=1))

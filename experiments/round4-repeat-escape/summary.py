"""Read compact artifacts, recalculate all key denominators, compare without corpus."""
from pathlib import Path
from collections import Counter
import sys, json, gzip
D=Path(__file__).resolve().parent
def read(n):
    data=(D/n).read_bytes()
    if n.endswith('.gz'):data=gzip.decompress(data)
    return json.loads(data)
def main():
    assert __debug__
    r=read('real.json');mk=read('marks.json');s=read('simulation.json.gz')
    historical=read('images.json');checks=read('checks.json')
    assert checks==dict(actual_runs_with_reused_masks=52459,projection_offsets=144,synthetic_arms=768)
    assert historical['followup']['documented_liturgical_contrast']['naive_length_without_d']==1
    result={}
    for sig in ('ZL','same','IT','RF'):
        lines=[r['section'][sig+'_'+z] for z in ('M','T')]
        def sumdict(items):
            c=Counter()
            for v in items:c.update(v)
            return dict(c)
        out=result[sig]=dict(all=sumdict([j['predict']['all']for j in lines]),
            known=sumdict([j['predict']['known']for j in lines]),
            exceptions=sum(j['all_table_min'] for j in lines),
            complete=sum(j[v]['complete']for j in lines for v in 'AB'),
            distinct_inconsistent_per_section=sum(j['ambiguous_codes'] for j in lines),
            first_after_run=sumdict([{f:j['followers']['repeated'][f]for f in('n','correct','baseline','prior_x','prior_y')}for j in lines]))
        assert out['all']['n']==sum(out['all'][a]for a in ['tp','fp','fn','tn'])
        assert out['all']['tp']==0
    assert result['ZL']['all']==dict(tp=0,fn=41,fp=1,tn=5202,n=5244)
    assert result['ZL']['known']['fn']==41 and result['ZL']['known']['n']==4019
    assert result['ZL']['first_after_run']==dict(n=35,correct=0,baseline=0,prior_x=35,prior_y=32)
    assert result['ZL']['exceptions']==105 and result['same']['exceptions']==29
    assert r['small_round_trips']==27993
    for z in 'MT':
        q=r['projected'][z]
        assert q['exclusions']['adj']==0 and q['exclusions']['same_lines']==72
        assert q['projected']['n']==q['original']['n']-q['original']['raw_adjacencies']
    for arm in ('fixed','permuted'):
        a=[q[arm] for z in s.values() for o in z.values()for q in o['runs']]
        x=result[arm]=dict(total=len(a),fail=sum(h['all_table_min']>0 for h in a),
                known=sumdict([h['known'] for h in a]),novel=sumdict([h['novel']for h in a]))
        assert len(a)==384
        assert all(h['known']['tp']+h['known']['fn']>0 for h in a)
        assert all((h['all_table_min']==0)==(arm=='fixed')for h in a)
    assert result['fixed']['known']['tp']==13602 and result['fixed']['known']['fn']==0
    assert result['fixed']['novel']['fn']==5619
    assert result['permuted']['known']['tp']==73 and result['permuted']['known']['fp']==1256
    hist=[a for k,a in mk.items()if k!='F120plus']
    strata=sorted({s for t in hist for s in t['strata']})
    m=result['marks']={k:sumdict([a['strata'].get(k,{})for a in hist])for k in strata}
    assert sum(a['n']for a in m.values())==sum(a['n']-1 for a in hist)
    assert m['no_mark']==dict(n=110574,exact=33,normalized=39)
    tags=sumdict(historical['editions']['raw_exact_no_mark'].values())
    assert tags['pairs']==30 and tags['different_lemma']==19 and tags['different_pos']==20
    result['morphology']=tags
    content=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    dest=D/'brief.json'
    if '--check' in sys.argv:
        assert dest.read_bytes()==content
        print('Checked: supplied summaries, 768 planted arms, 8 source strata and 4 transcription masks.')
    else:dest.write_bytes(content)
if __name__=='__main__':main()

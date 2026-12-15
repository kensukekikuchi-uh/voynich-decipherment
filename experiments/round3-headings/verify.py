"""Read-only aggregate and raw-feature cross-check. No internet or third-party package required."""
from pathlib import Path
import json, gzip
from statistics import median
from collections import Counter
from math import isclose
BASE=Path(__file__).resolve().parent
def get(p):
    x=(BASE/p).read_bytes()
    return json.loads(gzip.decompress(x) if p.endswith('.gz') else x)
def run():
    if not __debug__: raise ValueError('Run without -O')
    d,e,m,r,c,y,z=map(get,['measurements.json.gz','clearance.json.gz','margins.json.gz','results.json','context.json','matched.json','stars.json'])
    assert d['pages']==e['pages'] and len(m)==23 and m.keys()==d['pages'].keys()
    assert d['mapsha']==e['mapsha']=='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
    assert len(d['rows'])==3094 and len(e['rows'])==3146 and sum(map(len,m.values()))==1044
    marks=z['measurements'];ps={x['page']:x['label']for x in marks}
    assert ps.keys()==m.keys() and all(x['label']==ps[x['page']] for x in marks)
    assert len(marks)==301 and sum(x['dot']for x in marks)==145
    # Labels on pages were not selected from the pixel measurements.
    first={x['loc']:x for x in d['rows']if x['kind']=='first'}
    for name,a,b in [('fit',67,40),('test',58,42)]:
        q=r['physical'][name]
        assert q['p_initials']==a and len(q['p_tested_loci'])==b
        assert not q['p_separable']
        assert all(k not in first for k in q['p_coverage_missing'])
        assert len(q['p_coverage_missing'])==a-b
        assert all(first[k]['chars'].startswith('p') and first[k]['raw']['gap']==0 for k in q['p_tested_loci'])
    assert not r['separable_recovery']['testable']
    t=r['physical']['test']; assert sum(first[k]['raw']['shared']for k in t['p_tested_loci'])==2
    for kind,n,count,ge in [('inside',524,6,16),('between',523,451,512)]:
        picked=lambda obj:[a for a in obj['rows'] if ps[a['loc'].split('.')[0]]=='test' and a['kind']==kind and a['raw']['valid']]
        sample=picked(d); assert len(sample)==n
        assert all(x['zl']==x['it']==int(kind=='between')for x in sample)
        assert sum(x['raw']['gap']>=.525 and not x['raw']['shared']for x in sample)==count
        assert t['details'][kind]['raw']['clear']==count
        newer=[x for x in picked(e)if x['raw']['component_gap']is not None]
        assert len(newer)==n and all(x['zl']==x['it']==int(kind=='between')for x in newer)
        assert sum(x['raw']['component_gap']>=.525 for x in newer)==ge==c['test']['clearance'][kind]['raw']['n_ge0525']
    keys=set(t['p_tested_loci']+t['p_coverage_missing'])
    u=[x for x in e['rows']if x['kind']=='first' and x['loc']in keys and x['chars'].startswith('p')]
    assert len(u)==56 and all(not a['raw']['bandsep']for a in u)
    assert set(c['test']['residual_missing'])==keys-{x['loc']for x in u}=={'f105v.32','f107r.45'}
    assert [sum(x[k]['component_gap']>=.525 for x in u)for k in ('light','raw','dark')]==[1,4,9]
    assert median(x['raw']['component_gap']for x in u)==.31579
    offsets=c['test']['margins']['x']; assert offsets['p']['n']==53 and offsets['p']['closer_first']==31
    assert [round(offsets[k]['first_q25_50_75'][1],2) for k in ('p','t','continuation')]==[-.53,.02,0]
    assert [x['red_minus_neighbor']for x in c['PPEA_paraph']]==[-32,-39,-53.5]
    for label,n,left in [('fit',9,9),('test',19,15)]:
        q=y[label]['same_next'];pairs=q['pairs']
        assert q['n']==len(pairs)==n and sum(a['p_minus_t_first']<0 for a in pairs)==left==q['p_left_of_t']
        assert len({a[k]for a in pairs for k in ('p','t')})==2*n
        assert all(a['p'].split('.')[0]==a['t'].split('.')[0]for a in pairs)
    l=r['lexical']; assert [l['p']['results'][k]['test_interior_hits']for k in ['p','t','k','delete']]==[0,0,0,17]
    assert l['t']['results']['delete']['test_interior_hits']==11
    opt=l['p']['results']['delete']['incipits']
    assert opt['first']['in_training']==5 and opt['first']['in_test']==0 and opt['first']['test_types']==53
    assert opt['pair']['test_types']==opt['pair']['test_n']==58
    assert round(l['specificity']['p'],3)==.115
    h=r['controls'];assert h['F120']['independent_title_boundaries']['first']['in_test']==35
    assert [(h['PPEA_'+k]['post_paraph']['first']['test_n'],h['PPEA_'+k]['post_paraph']['pair']['test_types'])for k in 'FL']==[(380,330),(498,411)]
    for key,n,a,b,pairs,alt in [('dot',91,51,57,263,250),('red',87,49,56,244,223)]:
        pairs0=[(x,y)for x,y in zip(marks,marks[1:])if y['page']==x['page'] and y['serial']==x['serial']+1
                and x[key]!=None and y[key]!=None]
        assert len(pairs0)==pairs and sum(x[key]!=y[key]for x,y in pairs0)==alt
        seq=z['results']['adjacent'][key];assert (seq['pairs'],seq['alternations'])==(pairs,alt)
        expected=0.
        for page in ps:
            vals=[r0[key]for r0 in marks if r0['page']==page and r0[key]!=None]
            N=len(vals);k=sum(vals);edges=sum(x['page']==page for x,y in pairs0)
            if N>1:expected+=edges*2*k*(N-k)/(N*(N-1))
        assert isclose(expected,seq['shuffled_mean'])
        keep=[x for x in marks if x['eligible'] and x['initial'] in ('p','t') and x['label']=='test' and x[key]!=None]
        hits=sum((x['initial']=='p')==x[key]for x in keep)
        assert len(keep)==n and max(hits,n-hits)==a and sum(x['initial']=='p'for x in keep)==b
        stat=z['results']['test'][key];assert (stat['n'],stat['correct_max'],stat['constant'])==(n,a,b)
    for name,n,alts in [('F',569,410),('L',826,0)]:
        q=get('colours.json')[name]
        tags=[m['tags']for m in q['per_face'].values()]
        assert Counter(x for line in tags for x in line)==q['counts']==h['PPEA_'+name]['marks']
        avail={'rb','gr','bl'}
        edges=[(aa,bb)for line in tags for aa,bb in zip(line,line[1:])if aa in avail and bb in avail]
        assert len(edges)==n==q['adjacent'] and sum((aa=='rb')!=(bb=='rb')for aa,bb in edges)==alts==q['alternating']
    known=[x for x in marks if x['page']!='f107r' and x['red']!=None]
    assert len(known)==273 and sum(r0['dot']==r0['red']for r0 in known)==261
    print('OK: 23 sides, p gaps 0/42 and 0/56; 512/523 interword distance controls; alternating stars 250/263, red 223/244; no reading established.')
if __name__=='__main__':run()

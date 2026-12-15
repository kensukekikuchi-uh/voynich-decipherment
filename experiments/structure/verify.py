#!/usr/bin/env python3
"""Check the run's central denominators, calibration and reversible positive control."""
from inverse import *
import switch,geometry_switch,drawing_starts,q_triples
def check():
    for src in FILES:
        a=align(src)
        s=json.loads((HERE/'structure.json').read_text())['primary' if src=='ZL' else src]
        b=json.loads((HERE/'boundaries.json').read_text())[src]
        m=json.loads((HERE/'maxjoint.json').read_text())[src]
        p=pairs(a)
        assert len(p['line'])==s['results']['line']['n']==b['line']['MI']['n']==m['n']+m['discard_singleton']
        assert len(p['within'])==s['results']['within']['n']==b['within']['MI']['n']
        assert len(m['ranked'])==m['choices']==100
        assert all(t['p_max']>=t['p_plus'] for t in m['ranked'])
        assert m['ranked'][0]['p_max']>.05
        assert b['within']['MI']['delta']>.10 and abs(b['line']['MI']['delta'])<.01
        assert len({(x.page,x.no) for x in a})==len(a)
        # Verify the cited loci against the raw independently parsed transcriptions.
        loc={(l.page,l.no):'.'.join(l.words) for l in a}
        assert loc['f5v',3].startswith('qotcho.') and loc['f5v',4].startswith('qotor.')
        assert '.qol.qol.ol.' in loc['f75v',40]
        if src!='RF':assert '.okedy.okedy.qokedy.' in loc['f31r',10]
        if src!='VT':
            f7=[l for l in a if l.page=='f7r' and 7<=l.no<=9]
            assert [(l.words[0],l.words[l.seps.index('|')+1]) for l in f7]==[
                ('dshoy','shody'), ('okchey','shol'), ('qokechy','shckhy')]
        z=switch.dat(a)
        sw=json.loads((HERE/'switch.json').read_text())[src]
        for kind in ('leaf','section'):
            d=sw[kind]
            assert len(z)==d['all']['n']==sum(c['test_n'] for c in d['coefficients'].values())
            assert d['all']['switch_vs_same']['gain']>0
            assert d['all']['n']==d['head']['n']+d['inner']['n']
        if src=='ZL':
            assert len(z)==4221 and z['ini'].sum()==651
            assert switch.predict(z,'leaf')==sw['leaf']
            q=json.loads((HERE/'q_context.json').read_text())[src]
            assert switch.test(a)==q and q['collision']['variable']==38
            assert q['any']['qo_after_y']==[961,1356] and q['any']['qo_after_other']==[278,944]
            for sec,expected in [('H',(2,106)),('B',(12,40)),('S',(6,28))]:
                t=z[(z['sec']==sec)&(z['ini']==1)&(z['V']!=0)]
                assert (int(((t['y']*2-1)*t['V']==-1).sum()),len(t))==expected
        print(src,len(a),len(p['within']),len(p['line']))
    triples=q_triples.common()
    assert triples==json.loads((HERE/'q_triples.json').read_text())
    assert triples['intersection']['records']==2557
    xt=triples['intersection']['hand_variety_index']
    assert xt['repeated']==2 and xt['conflicting']==1
    assert [(h['page'],h['line'],h['trigram']) for h in xt['examples'][0]]==[
        ('f3r',20,['chol','odaiin','chol']),('f89r1',8,['chol','qodaiin','chol'])]
    assert triples['ZL']['same_page']['examples'][0][0]['page']=='f108r'
    data=json.loads((HERE/'drawing_starts.json').read_text())
    lines=align('VT')
    sample=drawing_starts.paired('ZL',{(l.page,l.no):l for l in lines},geometry_switch.locs(lines))
    assert sample==data['ZL_page_end']
    assert [sample['all'][k] for k in ('n','left_repeat','right_repeat')]==[237,10,46]
    vt,gm=geometry_switch.dataset()
    geo=json.loads((HERE/'geometry_switch.json').read_text())['variants']
    for cut,info in geo.items():
        t=gm[gm['gap']<=float(cut)]
        assert (t['i']==t['j']).sum()==info['same_index']
        assert (vt[t['k']]['V']!=t['v']).sum()==info['changed_V']
        assert len(t)==info['ordinal']['all']['n']==info['x']['all']['n']
    ls=align();L=latin(ls);enc=toy(L)
    assert sum(bool(w) for l in enc for w in l.words)==30807
    i=json.loads((HERE/'inverse.json').read_text())
    for k in ('within','line'):
        assert i['FramedLatin'][k+'_unframed']['observed']==i['Latin'][k]['observed']
    m=json.loads((HERE/'maxjoint.json').read_text())
    assert m['FramedLatin']['inverse_rank']==1 and m['FramedLatin']['inverse']['p_max']<.01
    assert m['FramedShuffled']['ranked'][0]['p_max']>.05
    s=json.loads((HERE/'positional.json').read_text())
    assert s['ZL']['page_pos0_lag1']['cycle']['total']==439
    h=json.loads((HERE/'opener.json').read_text())
    c=json.loads((HERE/'conditioned.json').read_text())
    t=json.loads((HERE/'prefix_predict.json').read_text())
    assert h['ZL']['erosion']['page_y']['openers']==271
    assert c['ZL']['conditioned_page_y']['openers']==84
    assert c['ZL']['fixed_kt_page']['movable']['n']==t['ZL']['kt']['variable']==67
    assert t['ZL']['kt']['both']['loss']<t['ZL']['kt']['loss_baseline']
    print('Checks passed: denominators, labels, null corrections, frame recovery, held-out prefix scores, q-context, locus checks.')
if __name__=='__main__':check()

"""Offline checksum-independent audit of primary numerical results."""
from score import *
def main():
    a,b,c=load()
    d=json.loads((HERE/'results.json').read_text())
    z=json.loads((HERE/'components.json').read_text())
    assert len(a)==133238 and c['candidate']==160504
    tr=~np.isin(a['folio'],HOLD);te=(a['raw_gap']>=0)&~np.isin(a['folio'],PILOT)
    assert tr.sum()==88148 and te.sum()==17710 and not set(a['folio'][tr])&set(a['folio'][te])
    g=blind(a[tr],b)
    assert g['mask_threshold']==.525
    assert [g['test'][k] for k in ('tp','fp','fn','lines','exact')]==[707,61,120,112,21]
    ii=linked(a)
    cc=discovery(a,ii[tr[ii]],ii[te[ii]])
    assert cc==d['connectivity'] and sorted(cc['selection'])==['ch','qo','sh']
    for tag,nn in [('ch',(285,52,406)),('qo',(329,41,462)),('sh',(174,38,227))]:
        r=cc['tests'][tag]['test_three_readings']
        assert (r['first'],r['second'],r['n'])==nn
    for tag,nn in [('ch',(305,83,393)),('qo',(2,0,3)),('sh',(72,23,94))]:
        r=cc['internal'][tag]['test_three_readings']
        assert (r['first'],r['second'],r['n'])==nn
    u=score_uncertain(a[tr],a[te],'raw','it')
    assert u['heldout']['auc']==.540359 and u['glyph_pair_only']['auc']==.721599
    assert u['heldout']['n']==230 and u['heldout']['split']==139
    r=z['96']['query']['qo']
    assert [r[k] for k in ('test_hits_unique','test_pred','truth_pairs')]==[436,638,660]
    assert sum(i['test_n'] for i in z['96']['clusters'])==19242
    with np.load(HERE/'component_centers.npz',allow_pickle=False) as f:
        assert f['centers'].shape==(96,102) and np.isfinite(f['centers']).all()
    print('OK: stored statistics, independent grouped spacing, pair transfer and morphology checks.')
if __name__=='__main__':main()


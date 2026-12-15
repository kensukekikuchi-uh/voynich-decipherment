"""A descriptive angle scale for actual whole positive-wheel division marks.
Do not turn the finite choice of visible VMS sectors into a significance test."""
from sources import BASE
import json,numpy as np
def run():
    d=json.loads((BASE/'division-results.json').read_text())
    out={}
    for name,k in [('positive_29_cells_including_blank','Wellcome'),('f67r2_rough_12_noninferential','f67r2')]:
        item=d[k]['geometric_sensitivity_using_all_rounded_priors']
        N=item['n'];rng=np.random.default_rng(14851475)
        a=rng.exponential(size=(10000,N));a=a/a.sum(axis=1)[:,None]
        vals=a.std(axis=1)/a.mean(axis=1)
        out[name]=dict(n=N,CV_observed=item['cv'],CV_independent_angle_median=float(np.median(vals)),
                      equal_or_more_regular=sum(bool(v<=item['cv']) for v in vals),n_uniform=10000,
                      plottable_threshold='not_a_significance_claim',reason='Rough VMS guide candidates were visually selected and some are unreadable' if k=='f67r2' else 'Notation known independently; comparator shows expectation scale rather than functional inference')
    (BASE/'angular-calibration.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':run()

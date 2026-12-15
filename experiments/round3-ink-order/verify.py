#!/usr/bin/env python3
"""Offline check on numerical archive. No third-party modules, network or images."""
from pathlib import Path
import hashlib,itertools,json,statistics as st,collections as co
D=Path(__file__).resolve().parent
def load(k):return json.loads((D/(k+'.json')).read_text())
def close(x,y,tol=3e-8):assert abs(x-y)<tol,(x,y)
def signs(values,stored):
    z=sum(values)
    v=[sum(x*y for x,y in zip(values,k)) for k in itertools.product([-1,1],repeat=len(values))]
    h=sum(y>=z-1e-11 for y in v)
    assert stored['extreme']==h and stored['permutations']==len(v)
    assert stored['same']==sum(y==0 for y in values) and stored['positive']==sum(y>0 for y in values)
    close(stored['p_upper'],h/len(v))
    close(stored['mean'],st.mean(values))
def check(table,totals):
    assert len(table)==8
    for key in ('base','closed'):
        T=totals[key];r={k:u[key] for k,u in table.items()}
        assert sum(u['n'] for u in r.values())==T['n_rows']==98
        assert sum(u['pairs'] for u in r.values())==T['adjacent_pairs']==86
        qs=co.defaultdict(list)
        for pg,U in r.items():
            if 'adjacent' in U:
                assert len(U['adjacent'])==U['pairs']
                for f in ('actual','displaced'):close(U[f],st.mean(e[f] for e in U['adjacent']))
                assert all(j['upper']+1==j['lower'] and 0<j['shift']<=2.5*U['pitch'] for j in U['adjacent'])
            close(U['effect'],U['displaced']-U['actual'])
            qs[layout['items'][pg]['quire']].append(U['effect'])
        assert len(qs)==6
        close(T['original'],st.mean(y['actual'] for y in r.values()))
        close(T['shifted'],st.mean(y['displaced'] for y in r.values()))
        signs([y['effect'] for y in r.values()],T['leaf'])
        signs([st.mean(v) for v in qs.values()],T['quire'])
layout=load('layout');verso=load('verso')
check(layout['items'],layout['totals'])
for k in ('strong','remove_reverse','both'):
    check({p:q['scores'][k] for p,q in verso['items'].items()},verso['totals'][k])
close(layout['totals']['base']['original'],.00460968)
close(layout['totals']['base']['shifted'],.009080642)
close(verso['totals']['both']['base']['original'],.000056279)
close(verso['totals']['both']['base']['shifted'],.001979375)
assert verso['totals']['both']['base']['leaf']['positive']==6
print('PASS 8 leaves, 6 quires, 86 neighboring pairs; 8 alignment variants and 16 sign tests recomputed')
c=load('checks');o=load('offset');s=load('stain');t=load('tail');m=load('contacts')
assert len(c['sources'])==25 and len(c['readings'])==4
for p,q in layout['items'].items():assert q['sha']==c['sources'][p]['sha']
assert c['split_smoothed']['f26r_f26v']['test']>.4
assert max(c['split_smoothed']['f26r_'+p]['test'] for p in ('f25v','f93v'))<.14
assert c['reverse_impacts']['f35r']['in_guard']==1.
assert all(c['reverse_impacts'][k]['in_guard']==0. for k in ('upper','lower','tail'))
assert min(t['match']['test'] for t in verso['items'].values())>.4
assert o['tests']['f26v_mirrored']['processed']['test']>.26
assert o['tests']['f25v_mirrored']['processed_no_reverse']['test']<.01
assert s['check_n']==s['affine_fit_n']==89 and s['accepted']==178
close(s['check_median_error_px'],1.440147477,1e-5)
for k in ('upper','lower'):
    assert s['zones'][k]['registered_dark_stroke_corr']>.8 and max(map(abs,s['zones'][k]['misplaced_80px']))<.081
    for camera in ('yale','lazarus'):
        e=s['zones'][k][camera];close(e['paper_or_paint'][1]-e['ink'][1],e['green_channel_difference'])
assert s['counterexample']['equal_after_8bit'] and s['counterexample']['opaque_layer_control_mean_difference']>.4
print('PASS two image registrations, signal/shift controls, reverse-side controls, optical-order counterexample')
assert len(c['readings'])==4 and all(q['first']=='ody' for q in c['readings'].values())
assert m['f79r']['max_fraction'][0]['word']==c['valid_last_line_boxes'][0]=='f79r.44.w3'
assert m['f79r']['restricted_top']['word']=='f79r.22.w5'
assert m['f94r']['least_fraction']==0. and m['f94r']['middle']['word']=='f94r.1.w5'
assert t['train_n']==1491 and t['training_neighbors']['support_with_any_lower_ink']==38
assert all('f79' not in l for l in t['train_pages'])
b=list(t['bank_controls'].values());assert len(b)==27 and sum(x>=t['target'] for x in b)==15
cut=st.quantiles(b,n=100,method='inclusive')[94]
close(cut,t['bank']['q95']);assert max(t['sensitivity'].values())<cut
assert t['same_template_test']['y']['n']==131 and t['same_template_test']['nr']['n']==61
assert abs(t['linear_contrast_injection']['0.15']['above_cutoff']-.34)<.001
print('PASS f79r coverage, four transcriptions, shape controls and bank comparison')
for filename,sha in [('PLAN.md','65d51c9de15a676b2d91f7d81e10a344ed78c1219215c37e2853244146efc53c'),
                     ('VERSO-PLAN.md','35af4a930fce392f92ba76cc35652de99c28fd19a430a5962371f594a2a6fe7f'),
                     ('TAIL-PLAN.md','44ba4a103642177496d4f849f162180a1a19841ca2223f0197e832822d81cc0b')]:
    assert hashlib.sha256((D/filename).read_bytes()).hexdigest()==sha
print('PASS original internal plans intact. This verifies summaries, not an image replay or a reading.')


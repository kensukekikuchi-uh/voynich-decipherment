"""Quick numerical checks of saved JSONs, usable even without downloading source texts."""
from pathlib import Path
import json
B=Path(__file__).resolve().parent
def read(k):return json.loads((B/(k+'.json')).read_text())
def run():
 a=read('anchors')
 assert all(v['label_loci']==299 for v in a.values())
 assert [a[v]['Bax']['Taurus']['words'] for v in ('ZL','IT','RF')]==[205,206,200]
 assert not any(v['Bax']['Taurus']['data']['stem']['count'] for v in a.values())
 assert [a[v]['seven_stars_label'] for v in ('ZL','IT','RF')]==['doaro','doaro','doary']
 key=read('stringkeys')
 assert key['tests']==24192 and key['survived_counts']==0
 dg=read('degrees')
 assert len(dg['models'])==11 and dg['models']['degree']['best_case_conflicting_tokens']==23
 assert len(dg['holdout_labels'])==90 and set(dg['train_labels']).isdisjoint(set(dg['holdout_labels']))
 assert dg['positive_control']['1.0']['correct_to_truth']==90
 assert min(r['held']['ZL']['exact_sign_rotation']['p'] for r in dg['models'].values())==.18
 r=read('rings')
 assert ('f73v.28','f73v.31','ykey') in {(x['first'],x['second'],x['reading']) for x in r['repeat_same_band']}
 assert r['panel_overlap']['ZL']['matched']['observed']==13
 assert all(v['N']==5120000 for v in r['clock']['ZL'].values())
 m=read('mansions')
 assert m['num_search_settings']==26880 and m['tests']['eq']['validation']['ZL']['reallocate_7']['obs']==1
 l=read('lapidary')
 assert l['loci'][-90:]==dg['holdout_labels']
 assert len(l['models'])==10 and l['planted_timing']['correct']==89
 for s,v in l['models'].items():
  z=v['held']['ZL']
  assert z['exact_sign_rotation']['N']==27000 and z['physical_ring_rotation']['N']==81920000
  assert min(z['exact_sign_rotation']['p'],z['physical_ring_rotation']['p'])>.09
 assert [l['models']['ascending_'+t]['held']['ZL']['correct'] for t in ('fixed','trained')]==[52,47]
 assert read('variants')['ZL']['yX_vs_X_any']['totals']==[158,25,36,433]
 y=read('ycheck')
 assert [y['ZL'][k]['diff']['net_gain'] for k in ('marker_y','page_bench')]==[.226907,-.003968]
 w=read('windrose')
 assert w['additional_lists']==6048 and w['wind_lists']==8640 and not w['passing']
 assert w['diagnostics']['max_equal_pairs']==0 and w['diagnostics']['max_same_delta_pairs']==1
 t=read('split_wheels')
 assert t['ZL']['base']['both_outer_Cc']['four_split_only']['tail']==1/3
 assert t['RF']['base']['both_outer_Cc']['counts']==[0,0]
 print('OK: anchor, keys, degrees, rings, mansions, lapidary, ycheck, variants, windrose, split_wheels')
if __name__=='__main__':run()

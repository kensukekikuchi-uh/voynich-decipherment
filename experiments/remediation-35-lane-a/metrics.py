#!/usr/bin/env python3
"""Read fixed result files only; verify scope and selected denominators independently."""
import hashlib, json, math, pathlib, sys
s=pathlib.Path(sys.argv[1]).resolve()
cases=json.loads((s/'stage-evidence.json').read_text())
assert set(cases)=={'A025','A037','A041','A049','A069','A073','A101','A113','A121'}
def read(a,k):
    return json.loads((s/a/'overlay'/cases[a]['case']/(k+'.json')).read_text())
def need(v,expected):
    assert v == expected,(v,expected)
    return v
o={}
a='A025'; q=read(a,'quantities');r=read(a,'adjudication');x=read(a,'extension')['identical']['highest']
sep=x['a']['daylight_range'][0]-x['b']['daylight_range'][1]
assert math.isclose(sep,5.36264051,abs_tol=2e-8)
o[a]=dict(published=len(q['rows']),nonempty=sum(t[4]>0 for t in q['rows']),strict=sum(t[-1] for t in q['rows']),
          separated_minimum_h_from_rounded_endpoints=round(sep,8),stored_minimum_h=x["separation"],word=x['word'],
          strictly_supported_controls=[len(r['strict_controls']),len(r['outcomes'])-len(r['targets'])],
          strictly_supported_targets=[len(r['strict_targets']),len(r['targets'])],pass_gate=r['gate_pass'])
need([o[a][k] for k in ('published','nonempty','strict','strictly_supported_controls','strictly_supported_targets','pass_gate')],[299,298,270,[0,11],[0,2],False])
a='A037';q=read(a,'result')
o[a]=dict(lines=len(q['author']),author_groups=sum(map(sum,q['author'].values())),author_f9v_5=q['author']['f9v.5'])
o[a]['editions']={k:dict(groups=v['eligible_groups'],missing=v['primary']['missing'],target_groups=v['group_sizes']['f9v.5'],
                            secondary_status=v.get('secondary',{}).get('score','not scored in this branch'))
                 for k,v in q['versions'].items()}
need(list(o[a].values())[:3],[22,174,[7,3]])
need([(v['groups'],len(v['missing']),v['target_groups']) for k,v in o[a]['editions'].items() if k.endswith('join')],
     [(101,3,[6,1,2]),(130,2,[6,1,2])])
a='A041';q=read(a,'result'); h=q['analyses']['H']['breakdown']['all']
o[a]=dict(narrow_all=need([h[k] for k in ('all','groups','literal','oke_start','qoke_start','other')],[68,337,0,30,36,2]),
          indicated_right=q['specified_right'],transfer=q['external']['eligible_for_transfer'],
          minima={e:{g:min(c['yes']['total'],c['no']['total']) for g,c in x.items()} for e,x in q['external']['plates'].items()})
need(o[a]['minima'],{'A':{'G':1,'r':2},'M':{'G':2,'r':2}})
a='A049';j=read(a,'result')
q=j['ZL-join']; c=q['coverage']; g=q['groups']['all']; one=q['groups']['one_position_per_type']
o[a]=dict(unseen=need(c['unseen_total'],251),position_ineligible=c['ineligible_unseen'],key_gap=c['rule_lacks'], scored=g['n'],
          correct=g['correct'],unequal=g['n']-g['correct'],by_type=[one['correct'],one['n']],
          row_order=[len(set(read(a,'anchor')['words'])),read(a,'anchor')['location']])
need(tuple(o[a][k] for k in ('position_ineligible','key_gap','scored','correct','unequal','by_type')),(62,20,169,142,27,[134,160]))
need(c['unseen_total']-c['ineligible_unseen']-c['rule_lacks'],g['n'])
a='A069'; q=read(a,'runs')
o[a]=dict(uncovered=need(read(a,'alphabet')['unresolved'],['e','r']),
          herbal={k:{l:[v['split'][l]['row']['ordered'],v['split'][l]['run']['ordered']]
                    for l in ('shor.ckhy.chol','chan.saiin')} for k,v in q.items()})
need(list(o[a]['herbal']),['IT','ZL','RF'])
for v in o[a]['herbal'].values(): need(list(v.values()),[[1,0],[1,0]])
a='A073';q=read(a,'exact');q2=read(a,'review');z=q['combined']
o[a]=dict(lines=need(sum(x[3] for x in q['counts_profile']),4160),
          occurrences=need(sum((x[1]+x[2])*x[3] for x in q['counts_profile']),2557),
          observed=need(z['observed'],1572),expected=z['expected'],upper_tail=z['inclusive_upper_tail'],
          botanicals=need(q['different_botanical_assignment_scores'],{'1572':24}),
          five_contexts=dict(fragment=sum(x[4][1:]=='Lf' for x in q2['jar_context']),
                             container=sum(x[4][1:]=='Lc' for x in q2['jar_context']),
                             prose=sum(x[4][1:]=='P0' for x in q2['jar_context'])))
need(o[a]['five_contexts'],{'fragment':1,'container':0,'prose':4})
a='A101';q=read(a,'scores')['editions']['ZL']; t=q['transfer']['pooled']['result']
def scores(x,p):
    m=x['aggregate'];return [m[p+'_joint_pairs'],m[p+'_candidate_pairs']]
o[a]=dict(positions=t['n'],leaves=t['leaves'],frames=t['frames'], informative=t['informative'],
          transfer_both_sameG=scores(t,'sameG'),transfer_both_diffG=scores(t,'diffG'),
          no_change_control_hands12=scores(q['exact_control']['pooled']['result'],'sameG'),
          no_change_control_hand3=scores(q['exact_control']['H3']['result'],'sameG'))
need(list(o[a].values()),[74,23,12,1,[0,188],[0,195],[0,1435],[0,1884]])
a='A113';q=read(a,'results');x=read(a,'geometry')['panels']['O-2-5-f193r']
pg=x['zones'];ps={m:min(math.dist([i,j],k) for k in pg.values()) for i,j,m,flag in x['reference_candidate_points'] if flag=='confirmed'}
o[a]=dict(geometric_match=need(q['source_exact_geometry_distinct_count'],1), complete_register=len(ps),
          closest_distance_by_confirmed_letter={m:round(d,4) for m,d in sorted(ps.items())},
          strict_gate_pass=need(q['source_threshold_4_strict_references_passes'],False),
          manuscript_measurable=[(k,v['strict_zones_measurable'],v['dedicated_marks']) for k,v in q['native_geometry_roles'].items()])
need(sum(d <= x['local_h']*2 for d in ps.values()),1)
need(o[a]['manuscript_measurable'],[('V-f67v2',1,0),('V-f70r2',5,0)])
a='A121';r=read(a,'observations')['images'];codes=[c for x in r.values() for c in x.split()]
o[a]=dict(sources=len(read(a,'checked')),plates=len(r),codes=len(codes),root_only_single_thick=sum(c.startswith('RS') for c in codes))
need(list(o[a].values()),[46,13,18,0])
print(json.dumps(o,indent=2,ensure_ascii=False,sort_keys=True))


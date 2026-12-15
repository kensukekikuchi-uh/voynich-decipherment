#!/usr/bin/env python3
"""Hash-first inspection of the eight pinned result sets without recomputing manuscript text."""
import pathlib,json,sys,hashlib,math,gzip
B=pathlib.Path(sys.argv[1]);P=pathlib.Path(__file__).resolve().parent
m=json.loads((B/'stage-evidence.json').read_text())
assert set(m)=={'A015','A035','A055','A058','A139','A146','A166','A171'}
def src(i,x):return B/i/'overlay'/m[i]['case']/x
def one(i,f):return json.loads(src(i,f+'.json').read_text())
def need(v,w):assert v==w,(v,w);return v
u={}
a='A015';d=one(a,'gate');z=json.loads((P/'a015-boundaries.json').read_text())
u[a]={'stages':{k:d['stages'][k] for k in ('rows','dict_genera','numbered','marked','headgroups','aliases','overlap_heads','overlap_with_alias')},
      'strict_alias_pairs':need(z['stop_unreadable']['aliases'],26),'required_for_scoring':8,'scored':0}
need(list(u[a]['stages'].values()),[123,111,1551,500,79,37,2,0])
a='A035';d=one(a,'optima');f=one(a,'toys'); compressed=src(a,'counterfactuals.jsonl.gz')
need(hashlib.sha256(compressed.read_bytes()).hexdigest(),'c976180a1a1a7a11a8b659c6b01fa0762e8ff42fbc70729fff983e57a1ff4294')
st={}
for k,val in d.items():
  for model in ('literal','freeo','rekey'): need(val[model]['lower'],val[model]['upper'])
  if '/both/full'in k or '/both/leaf'in k:
    st[k]=[val['n'],val['literal']['lower'],val['freeo']['lower']]
u[a]={'fixed_n_errors_o_optional':st,'exact_modes':len(d)*3,'synthetic_cases':need(len(gzip.decompress(compressed.read_bytes()).splitlines()),256),
      'small_exact_cases':need(f['exact_brute']['cases'],144)}
need(st,{'Astrolabium/both/full':[144,34,34],'Astrolabium/both/leaf':[39,0,0],'Vic/both/full':[145,22,22],'Vic/both/leaf':[39,0,0]})
a='A055';d=one(a,'scores');j=d['coverage']['chosen']
u[a]={'inspected':need(d['coverage']['inspected'],354),'eligible':need(d['coverage']['eligible'],8),'position':need([j['loc'],j['start']],['f13r.1',6]),
      'both_decline_unknown':not any(d[w]['D']['offered']for w in ('reader1','reader2')),
      'reference_E_exact':[sum(d[w]['E']['literal'])for w in ('reader1','reader2')],
      'reference_C_orthographic':[sum(d[w]['C']['orthographic'])for w in ('reader1','reader2')]}
need(u[a]['reference_E_exact'],[0,0]);need(u[a]['reference_C_orthographic'],[0,1])
a='A058';x=one(a,'layout')['markers']; y=one(a,'order')['summary']
g=one(a,'register')['tests']
u[a]={'side_count':need(x['side_count'],23),'marker_records':need(x['marker_records'],322),'unmarked_tail_f116r':need(x['pages']['f116r']['tail'],23),
      'tail_other_sides':x['other_tails'],'ends116':{k:[v['ending116'],v['n']]for k,v in y.items()},
      'false_zero_control':need([y['zero']['false_controls_placed_last'],y['zero']['false_controls']],[245,245]),
      'reverse_transmission_diagnostic_f116v':[[g[k]['check'],g[k]['median_check_ncc']]for k in ('1006277:1006276:flip1','d116:1006276:flip1')]}
need(u[a]['ends116'],{'zero':[49,49],'unobserved':[0,49],'mean':[30,49],'proxy':[42,49]})
a='A139';d=one(a,'scores');q=one(a,'visual')['accuracy']['all'];f=one(a,'localized')
u[a]={'gate':need(d['gate'],False),'correct_in_64':[q['read1']['exact'],q['read2']['exact']],
      'ZL_local_same_frame':[f['ZL']['S3']['first'][k]for k in ('sameFrameWins','sameFrameLosses')],
      'location_and_spelling_agree_local':[f['shared']['S3']['first'][k]for k in ('sameFrameWins','sameFrameLosses')]} 
need(list(u[a].values()),[False,[61,62],[29,2],[17,3]])
a='A146';q=one(a,'observations');d=q['f17r_ordinary_reverse_diagnostic']
u[a]={'source_count':need(len(q['inputs']),11),'paired_terms':need(q['paired_vocabulary_on_f17r_manually_qualified'],0),
      'held_out_run':need(q['heldout_translation_test_performed'],False),'diagnostic_types':sorted(d)}
a='A166';d=one(a,'input');n=d['files'];t=d['physical']
u[a]={'body_line':need([t['physical_line'],t['n_body_lines']],[16,45]),
      'h_it_zl_strict_wide':[[n[x]['target'][k]['n_slots']for k in ('false','true')]for x in ('H','IT','ZL')],
      'h_full_strict_wide':[n['H']['full_input_counts']['all_h'][p]for p in ('strict_slots','wide_slots')]}
need(u[a]['h_it_zl_strict_wide'],[[13,13],[13,13],[12,14]])
need(u[a]['h_full_strict_wide'],[37042,37919])
a='A171';p=one(a,'projection')['ZL'];s=one(a,'shifts')['ZL']['counts']['bath'];d=one(a,'study')['results']
u[a]={'ZL_predicted_distinct_pairs_then_at_actual_positions':[p['unique_pairs'],p['after_check_distinct_pairs']],
      'ZL_cyclic_gte':[sum(z>=s['observed'] for z in s['shifts']),len(s['shifts'])],
      'qokedy_rank':{x:d[x]['split']['rank']['q_rank']for x in ('IT','ZL','RF')}}
need(list(u[a].values()),[[51,4],[185,199],{'IT':15,'ZL':16,'RF':24}])
print(json.dumps(u,indent=2,sort_keys=True))


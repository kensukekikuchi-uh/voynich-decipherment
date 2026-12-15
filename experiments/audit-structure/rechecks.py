# Read-only narrowly scoped checks; package data and public transcriptions only.
# Usage: python -B rechecks.py GIT_REPOSITORY FROZEN_EXPERIMENT_ROOT
from verify_snapshot import *
def lines(s):return s.splitlines()
def json_at(i,f):return json.loads(k(by[i],f))
by={q['id']:q for q in Q}
from collections import Counter
from math import comb,prod,isclose
from itertools import permutations
# independent arithmetic, not archived verifiers
j=json_at('A001','lapidary.json')['models']['ascending_fixed']['held']['ZL']
print('A001',j['n'],j['correct'],j['null_expected_hits'],j['exact_sign_rotation']['at_least']/27000,j['physical_ring_rotation']['at_least']/81920000)
j=json_at('A005','ink.json');rs=j['co_visible_pairs'];out=[e for r in rs.values() for e in r['pairs']]
print('A005',len(rs),len(out),sum(e['maximum_gap_fraction']<=.05 and not e['paragraph_break'] for e in out),min(e['maximum_gap_fraction'] for e in out))
print('A005 control',Counter(e['loc'][0]==e['loc'][1] for e in j['actual_same_line_control']['pairs'] if e['strict']))
j=json_at('A009','screen.json')
print('A009',[(mode,j['ZL']['checks'][mode]['selected'],j['ZL']['checks'][mode]['clean'])for mode in sorted(j['ZL']['checks'])])
z=j['ZL']['checks']['all_wide'];print(z['short_rare'],z['distinct'],z['max_count'],z['max_valid_triples'])
j=json_at('A013','tests.json')['sources']['ZL']['rows']
allp=json_at('A013','limits.json')
for half in ('all','early','late'):
 rows=[r for r in j if (half=='all' or r['half']==half) and r['n']]
 z=Counter((bool(r['F']),r['f'])for r in rows)
 groups=collections.defaultdict(list)
 for r in rows:
    if r['f']!='?':groups[r['language'],r['tercile']].append(r)
 best=1.
 for group in groups.values():
    n=len(group);u=sum(x['F']>0 for x in group);v=sum(x['f']=='Y' for x in group);m=min(u,v)
    best*=comb(u,m)*comb(n-u,v-m)/comb(n,v)
 assert isclose(best,allp[half]['Ff']['attainable_min_p'])
 print('A013',half,[z[a,b]for a in (True,False)for b in ('Y','N','?')],best)
l=json_at('A017','locked.json')
s=json_at('A017','targets.json')['rechecked']
def decode(xs):
    return tuple(x for w in xs for x in w.split('.'))
for v,rows in l.items():
 a=[decode(r['fields']) for r in rows];b=[decode(t)for t in s]
 seen=[{w[i:i+6]for i in range(len(w)-5)}for w in b]
 aa=[[(l,j) for l in range(len(w)-5) for j in range(6) if '?' not in w[l:l+6] and w[l:l+6] in seen[j]]for w in a]
 print('A017',v,sum(map(len,a)),sum(map(len,b)),sum(map(len,aa)),[len(o)for o in aa])
j=json_at('A021','bounds.json')['cases']
for k1,r in j.items():
 st=r['all']; v=st['suffix_preserved']['2']['bounds']; assert v['mono_min']/v['n']>.85 and v['bi_min']/v['n']>.7
 print('A021',k1,v['n'],v['mono_min'],v['bi_min'])
j=json_at('A025','extension.json')['identical']['highest']
print('A025',j['a']['locus'],j['b']['locus'],j['a']['daylight_range'][0]-j['b']['daylight_range'][1],len(json_at('A025','adjudication.json')['strict_controls']))
j=json_at('A029','native.json')
print('A029',[(prod(len(o) for o in j[x]['choices'])) for x in ('direct_reverse','observed_reverse')],j['archive_counts'],j['ordered_slots']['count'] if isinstance(j['ordered_slots'],dict)and 'count'in j['ordered_slots'] else '')
j=json_at('A033','result.json')['sound_from_printed_V']
for mode in list(j):
 x=j[mode]; m=x['matrix'];d0=sum(m[i][i]for i in range(7))
 rank=sum(sum(m[i][o[i]]for i in range(7))<=d0 for o in permutations(range(7)))
 assert rank==x['permutations_tying_or_better'];print('A033',mode,d0,rank)
j=json_at('A037','result.json')
for mode,v in j['versions'].items():
 print('A037',mode,sum(bool(w)for w in v['training'].values()),v['primary']['status'],v.get('secondary',{}).get('score','n/a'))

by={q['id']:q for q in Q}
def at(i,f):return json.loads(k(by[i],f))
from collections import Counter
from math import comb,gcd
from itertools import permutations
from fractions import Fraction
import decimal
a=at('A041','result.json')['analyses']['H']
print('A041',a['breakdown']['all']['groups'],sum(a['line_hits'].values()),sum(i['starts_ok_oc'] for i in a['right'].values() if i),sum(i['contains_oke'] for i in a['right'].values() if i))
a=at('A045','witness.json')['common']
tx=[]
for f in ['ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt']:
 p=SRC/f if (SRC/f).is_file() else SRC/'structure'/f
 s=[re.sub(r'[^a-z]','',re.sub(r'<[^>]+>','',l.split('>',1)[1]))for l in p.read_text().splitlines() if re.match(r'^<f77r\.(1[3-9]|2[0-2]),.P0>',l)]
 assert len(s)==10
 t=''.join(s);assert len(t)==497 and not any(c in t for c in ['m','?']) and sha(t.encode())==a['sha256'];tx.append(t)
print('A045',len(tx[0]),len(set(tx)),a['minimum_words_without_priority'])
a=at('A049','result.json')['ZL-join']
v=a['coverage'];o=a['groups']['all']
print('A049',v['unseen_total'],v['ineligible_unseen']+v['rule_lacks'],sum(r['hit'] for r in a['rows']),len(set(r['eva'] for r in a['rows'])),o['n'],o['controls'])
a=at('A053','result.json')
for n in ['original71','transfer','any']:
 y=a['Public']['both'][n];print('A053',n,y['cells'],y['unknown_ty'],y['PPV_bounds'])
print('A053 original fisher',float((comb(16,4)*comb(55,1)+comb(16,5))/comb(71,5)))
a=at('A057','all_orders.json')
print('A057',[(e,[(w,sum(p['retained']for p in z.values()))for w,z in vals.items()])for e,vals in a['tests'].items()])
a=at('A061','routes.json')['metrics']['observed']
print('A061',a['exact']['D8']['N']*a['exact']['D8']['ge_fraction'],round(a['similar']['S8']['N']*a['similar']['S8']['ge_fraction']))
def check_proof():
 q=by['A065']
 dr=REPO/path(q)
 for f in ['verify_tree.py','tree_literal.json','tree_variant.json','tree_robust.json','r2_folds.json']:
    assert get(q,f)==(dr/f).read_bytes()
 b=subprocess.check_output([sys.executable,'-B',str(dr/'verify_tree.py'),str(SRC/'ZL3b-n.txt')])
 assert json.loads(b)==at('A065','tree_verified.json')
 print('A065',[v['possible_observed_dictionaries']for v in json.loads(b).values()])
check_proof()
a=at('A069','runs.json')
print('A069',list(a))
a=at('A073','exact.json');D=[1];den=1;offset=0
for n,i,m,reps in a['counts_profile']:
 # use actual ordered pairs of indices, not frequencies of role pairs.
 if not i and not m:continue
 roles='I'*i+'M'*m+'O'*(n-i-m)
 z=Counter(int(roles[first]=='I')+m-int(roles[first]=='M')-int(roles[last]=='M')
           for first,last in permutations(range(n),2))
 # subtract per-row constant and trim outcomes that can no longer contribute,
 # by convolving nonnegative integer coefficients; use only role counts among order-free null.
 lo,hi=min(z),max(z);offset+=reps*lo
 if lo==hi:continue
 g=gcd(*z.values());den*=pow(n*(n-1)//g,reps)
 for _ in range(reps):
    out=[0]*(len(D)+hi-lo)
    for c,h in z.items():
       i0=c-lo
       for j,x in enumerate(D):out[j+i0]+=x*(h//g)
    D=out
assert sum(D)==den
with decimal.localcontext() as ctx:
 ctx.prec=24
 p=str(decimal.Decimal(sum(D[a['combined']['observed']-offset:]))/decimal.Decimal(den))
 assert p==a['combined']['inclusive_upper_tail']
print('A073',p,sum(x[3] for x in a['counts_profile']),sum((x[1]+x[2])*x[3] for x in a['counts_profile']))
a=at('A077','label_counts.json')
print('A077',a['ZL']['repeat'],a['ZL']['full']['p_two_sided'] if 'p_two_sided'in a['ZL']['full']else list(a['ZL']['full']))

by={q['id']:q for q in Q}
def at(i,f):return json.loads(k(by[i],f))
def getkeys(hold):
 return [p for p in hold]
a=at('A081','word-test.json')['results']
key=next(j for j in a if j=='ZL3b-n/first/split/0')
print('A081',len(a),{j:a[key][j] for j in ('slots','unreadable','nine','nine_with_eight_distinct')},at('A081','sign-test.json')['summary'])
a=at('A089','exact.json')
for key in ['position','strict']:
 for label,v in a[key].items():
    r=v['real_minus_exact_null'];print('A089',key,label,(r['x']+r['back_x']-r['row']-r['back_row'])/2)
a=at('A097','image-result.json')
print('A097',sum(a['blind_angle_error'])/len(a['blind_angle_error']),[(f,sum(j==1 for j in a[f]['per_slot_rank']),a[f]['n_D17_ge'])for f in ['blind','manual_held_center_sensitivity']])
a=at('A105','audit.json')
print('A105',sum(x['members']for x in a['limited_phrase_search'].values()),a['catalog']['KtoM-all']['total'],a['catalog']['MtoK-all']['total'])
a=at('A109','f70r1_counts.json');q=a['rows'];st=at('A109','stolfi_crosscheck.json');print('A109',len(q),sum(n>0 for _,n,_ in q),sum(n for _,n,_ in q),sum(n+b for _,n,b in q),sum(st['printed_nonempty_counts_in_order']))
a=at('A113','results.json');print('A113',a['source_exact_geometry_distinct_count'],a['source_h_sensitivity'], a['source_threshold_4_strict_references_passes'],a['foxton_calibration'])
a=at('A121','checked.json')
name='B33rplate.jpg'
if os.environ.get('AUDIT_B33R_PLATE'):
 assert sha(P(os.environ['AUDIT_B33R_PLATE']).read_bytes())==a[name]['sha256']
 print('A121',name,'SHA OK')
a=at('A125','results.json');assert abs(1-.05**(1/8)-a['zero_of_N_one_sided_upper_95_independent_detectable_frequency'])<1e-9
print('A125',a['inside_dedicated_primary_total'],a['word_distance_unidentified_by_position'],1-.05**(1/8),1-.05**(1/7))

by={q['id']:q for q in Q}
def at(i,f):return json.loads(k(by[i],f))
from collections import Counter
import gzip,io,math
a=at('A129','gate.json');co=a['pairs']['readerC_readerLg']
print('A129',a['panel_search'],a['median_half_spacing'],len(co['L']['mapping']),len(co['R']['mapping']),[(k,z['chars'],len(z['full_words']))for k,z in a['printed_unquestioned_optimistic'].items()])
a=at('A133','condition_results.json')
print('A133',[(k,a[k]['current_front_mount_visible'],a[k]['fine_through_evidence_scoreable'])for k in ('f57v','f70r1')])
a=at('A137','text.json');print('A137',[(ed,len(a[ed]['f2r']))for ed in ('ZL','IT','VT','RF','GC')])
a=at('A141','result.json');print('A141',a['mark_cross_witness_exact'],a['of'],a['wrong_fixed_table_same_column_n'],a['wrong_gospel_same_observed_row_n'],a['verified_native_reference_chains'])
a=at('A145','scores.json')
j=a['all'];d=a['quality']
assert d['wide']+d['narrow']==j['available'] and sum(d.values())==16148
print('A145',sum(d.values()),j['available'],j['nsites_matched'],j['n_pairs'],j['narrow']/j['available'],j['matched_loss'])
a=at('A149','proof-audit.json');print('A149',a['cases'],a['example'],a['certificates']['covers'])
s=(SRC/'ZL3b-n.txt').read_bytes()
assert sha(s)=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
out=[];q=''
for l in s.decode('latin1').splitlines():
 m=re.search(r'\$Q=(\w)',l)
 if m:q=m[1]
 if q!='M':continue
 m=re.match(r'^<[^.>]+\.\d+,.P0>\s*(.*)$',l)
 if not m:continue
 txt=re.sub(r'<[^>]*>|[.,{}]','',m[1].replace('<~>','?'))
 txt=re.sub(r'\[[^\]]*\]|@\d+;', '\u2603',txt)
 out.append(txt)
count=sum(1 for m in re.finditer(r'(?=edyqok)',''.join(out)))
assert count==a['example']['sourceCount']
a=at('A153','frequency-audit.json')
raw=k(by['A153'],'origin-sections.tsv')
v=list(csv.DictReader(io.StringIO(raw),delimiter='\t'))
print('A153',sum(int(r['blocks'])for r in csv.DictReader(io.StringIO(k(by['A153'],'audit.tsv')),delimiter='\t')if r['edition']=='H'),a['rows'],a['uniqueRows'],[(r['archive'],r['listed_frequency'],r['nontranscription'],r['inline'],r['payload'])for r in v if r['token']=='plant'])
a=at('A157','fig20.json')
print('A157',[(t,max(a[t]['results'],key=lambda j:a[t]['results'][j]['correlation']))for t in ('left','right')],a['princeton']['Date'])
a=at('A161','result.json')
from itertools import permutations
cnt=Counter(sum(x==y for x,y in zip(a['modern_confirmed_only'],p))for p in permutations(['dill','maythe','sawthistill','sorrel']))
assert cnt=={int(k):v for k,v in a['sense']['hist'].items()}
print('A161',sorted(cnt.items()))
a=at('A165','maxjoint.json')
print('A165',[(e,a[e]['ranked'][0]['p_max'])for e in ('ZL','IT','RF','VT')])
a=at('A169','result.json')
print('A169',[(v,len(z['tests']['cited']['unspaced_f84v']),z['query_minimum'][0],z['permutations_any_face'])for v,z in a['native'].items()])
a=at('A173','hubs.json')['ZL2b']['strict'];v=a['same_hand_and_layout']
print('A173',len(a['common']),len(v['atleast']['G_count']),a['target']['named_tokens'],a['target']['G_count'])



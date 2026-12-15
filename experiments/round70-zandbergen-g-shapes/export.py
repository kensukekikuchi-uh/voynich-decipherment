#!/usr/bin/env python3
"""Compact text output, with no source images or entire transcriptions."""
import argparse
import csv
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('full',type=Path)
p.add_argument('out',type=Path)
a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
D=json.loads(a.full.read_text())

def tsv(name,header,rows):
    with (a.out/name).open('w',encoding='utf-8',newline='') as f:
        o=csv.writer(f,delimiter='\t',lineterminator='\n')
        o.writerow(header)
        o.writerows(rows)


tsv('CASES.tsv',('edition','folio','locus','group_idx','line_groups','quire','hand','currier',
        'position','attested','fixed_stem','candidates_y_dy_s_m_d_o_l_r_n_none_in_other_quire_currier',
        'same_hand','all_hand_currier','crossslot','same_position_counts_y_dy',
        'stratified_Rarefraction','Rarefraction_same_position'),
    ((e,r['folio'],r['line'],r['n_word'],r['count'],r['quire'],r['hand'],r['currier'],
        r['position'],r['word'],r['stem'],r['support_currier'],r['support_hand'],
        r['support_all'],json.dumps(r['cross_edition'],sort_keys=True,separators=(',',':')),
        (r['at_same_position'] or {}).get('matching'), 
        json.dumps(r['main'],sort_keys=True,separators=(',',':')),
        json.dumps(r['at_same_position'],sort_keys=True,separators=(',',':')))
    for e,rs in D['cases'].items() for r in rs))
tsv('GTOKENS.tsv',('edition','scope','folio','locus','group_idx','line_groups','locus_type','position','word'),
    ((e,k,*row) for e, ds in D['editions'].items() for k,d in ds.items() if k=='all' for row in d['g_sites']))
tsv('COUNTS.tsv',('edition','scope','loci','raw_slots','clean_slots','all_g','group_final_g','standalone_g','inside_g',
        'dg_group_final','dg_line_final','dy_group_final','dy_line_final','ddy_group_final','ddy_line_final','dd_group_final',
        'g_line_final','y_group_final','y_line_final','m_group_final','m_line_final'),
    ((e,k,*[d[z] for z in ('loci','n_raw_slots','n_clean_slots','all_g','terminal_g','whole_g','internal_g')],
        *[d['adjacent_sequences'][q][t] for q,t in [('dg','end_group'),('dg','end_line'),
        ('dy','end_group'),('dy','end_line'),('ddy','end_group'),('ddy','end_line'),('dd','end_group'),
        ('g','end_line'),('y','end_group'),('y','end_line'),('m','end_group'),('m','end_line')]])
        for e,ds in D['editions'].items() for k,d in ds.items()))

def agree(orig,x):
    if x is None:return "not_safely_aligned"
    if orig==x:return "identical_complete_group"
    if x.endswith('g'):return "other_group_ends_g"
    return 'literal_last_'+x[-1] if x else "empty"

by={}
for e,r in D['cases'].items():
    exact=[x for x in r if all(w==x['word'] for w in x['cross_edition'].values())]
    by[e]={'all4_same_complete_group_n':len(exact),
          'in_other_quire_same_Currier_y_dy_hits':[sum(a['main'] is not None and a['main']['matching'][i]>0 for a in exact) for i in range(2)],
          'by_edition': {k:dict(Counter(agree(a['word'],a['cross_edition'][k]) for a in r))
                         for k in r[0]['cross_edition']}}
small={'full_result_sha256':sha256(a.full.read_bytes()).hexdigest(),'exact_mark':by}
small.update({k:D[k] for k in ('qualifiers','formula_small_checks','compare','masked_controls')})
(a.out/'SUMMARY.json').write_text(json.dumps(small,indent=2,sort_keys=True)+'\n')

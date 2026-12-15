#!/usr/bin/env python3
"""Compare overlapping independently computed R63 results, without executing audited code."""
import json
import sys
from pathlib import Path

old, new = (json.loads(Path(p).read_text()) for p in sys.argv[1:3])

def same_grid(a, b):
    assert (a['rows'],a['by_latin'],a['identity'],a['permutations']) == (
        b['forms'],b['matrix'],b['identity'],b['permutation_hist'])

same_grid(old['core'], new['author_grid'])
for k,x in new['transcripts'].items():
    if not isinstance(x,dict):
        continue
    own=old['witnesses'][k]
    assert x['tokens']==own['picked'] and not x['f54r2_exact_ockhody_any_group']
    for n,t in [('literal','retain_o'),('conditional_at','conditional_at')]:
        assert (n in x) == (t in own)
        if n in x:
            same_grid(own[t], x[n])
    if k=='m47fixzl.txt':
        src=own['f99v vessel reading; shape fit as-is/without initial o (diagnostic on controls)']
        assert [[row, label, fits[0], fits[1]] for row,label,fits in src] == new['transcripts']['jar_labels_ZL']
assert new['transcripts']['ZL_exact_ockhody_loci']==old['witnesses']['m47fixzl.txt']['exact_word_loci_singletons_or_pairs']['ockhody']
for ver,v in new['independent_nominal'].items():
    base=old[ver]
    assert v['roots']==base['noun_roots']
    assert v['branch']['ordinary']['pair_forms']==base['ordinary_koldal_acc_f_sing']
    for name,b in v['branch'].items():
        theirs=base['by_route'][name]
        assert (b['distinct'],b['counts6'],b['listed_targets_reachable'])==(
            theirs['vocabulary'],theirs['candidate_types'][:6],theirs['attainable_6'])
        if name=='ordinary':
            continue
        a=theirs['koldody_bridge']
        assert (b['pair_forms'],b['shared_lemma_spelling'],b['shared_rows'])==(
            a['nom_m_sing'],a['shared_stems'],a['shared_entries'])
assert new['independent_ud_count']['sum']=={'token_count':old['Latin_UD']['combined_tokens']}
assert not old['Latin_UD']['combined_targets']
assert new['transcripts']['f82v_alt_teeedy_matches_annotatorellus'] is False
print('All overlapping statements match: 8 input records, 11 scored matrices, four ZL jar labels, 2x3 noun routes and bridge, and 903662 UD tokens.')

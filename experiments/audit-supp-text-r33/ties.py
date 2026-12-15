#!/usr/bin/env python3
"""Post-hoc uncertainty: change only Pali tie breaks; no held names in selection."""
import argparse
from collections import defaultdict
from pathlib import Path
from random import Random
from fractions import Fraction
import json
import re
import sqlite3
from zipfile import ZipFile
from crosscheck import asci, edits, rank, sha

def run(source, manual, frozen):
    # These are Basra's public source bytes. No remote code is run.
    assert sha(source/'m30paper7.md')=='c4c4c25c3772709320be77a70cfa537e060661e795805d9fda672620c4ce5223'
    assert sha(source/'m30kb4.zip')=='4482bf2e013321e934e5d2acef173dcfdd06fc7838f60bf5b1968bae07441c24'
    rows=[l.strip('|').split('|') for l in (source/'m30paper7.md').read_text().splitlines()[721:734]]
    ids=tuple(int(r[2]) for r in rows)
    words=tuple(asci(r[0]) for r in rows)
    q=tuple(asci(r[1].split('(')[0]) for r in rows)
    co = sqlite3.connect(':memory:')
    with ZipFile(source/'m30kb4.zip') as z:
        co.deserialize(z.read('translation/voynich_v20_corpus.db'))
    co.execute('PRAGMA trusted_schema=OFF')
    co.execute('PRAGMA query_only=ON')
    groups=defaultdict(set)
    nraw=0
    for f,eva,decoded in co.execute("SELECT folio,eva,decoded_v17 FROM tokens WHERE is_label=0 AND paragraph IN ('P','P1','P2')"):
        if not re.fullmatch(r'f(?:10[3-9]|11[0-5])[rv]|f116r',f):
            continue
        nraw+=1
        if (not re.fullmatch('[a-z]+',eva or '') or not re.fullmatch('[a-z]+',decoded or '') or decoded in words):
            continue
        groups[len(decoded)].add(decoded)
    co.close()
    ntypes=sum(len(x) for x in groups.values())
    strata=[]
    for a,b in zip(words,q):
        z=defaultdict(list)
        for x in sorted(groups[len(a)]):
            z[edits(x,b)].append(x)
        strata.append([z[d] for d in sorted(z)])

    def select(rng):
        seen=set();seq=[];candies=[]
        for ordered_lists in strata:
            for ties in ordered_lists:
                good=[x for x in ties if x not in seen]
                if good:
                    w=(rng.choice(good) if rng else good[0])
                    candies.append(len(good));seen.add(w);seq.append(w);break
            else:
                raise RuntimeError('ran out of candidates')
        return seq,candies

    syntax_allow = {'Bell','Sh'}
    source_names = {k:[asci(w) for w in v] for k,v in json.loads(manual.read_text()).items() if k in syntax_allow}
    ref = json.loads((frozen/'control.json').read_text())
    parents = json.loads((frozen/'stats.json').read_text())
    assert (nraw,ntypes)==(ref['slots'],ref['types'])
    old,ties0 = select(None)
    assert old == [ref['selection'][str(i)]['chosen'] for i in ids]
    assert ties0 == [ref['selection'][str(i)]['tied_best'] for i in ids]

    def scores(seq,key):
        mat=[[round(Fraction(1000*edits(w,b),max(len(w),len(b)))) for b in source_names[key]] for w in seq]
        return rank(mat,ids,False)

    def percentile(ys,n):
        return sorted(ys)[n*len(ys)//100]

    rng=Random(33262026)
    d={k: [] for k in source_names}
    distinct=set()
    for _ in range(2000):
        seq,_ = select(rng)
        distinct.add(tuple(seq))
        for key in d:
            d[key].append(scores(seq,key))
    out={'N':2000,'seed':33262026,'n_distinct_13_item_arrays':len(distinct),
         'tie_lengths_in_ascii_route':ties0,'Pali_only_source':'V7 paper table; no Bell/Sh comparison until after all thirteen selections'}
    for key, rows in d.items():
        v7=parents['V7 to '+key]['sum_cost']
        s=[x['cost_sum'] for x in rows]
        out[key]={'V7_reported_score':v7,'absolute_range_in_sample':[min(s),max(s)],
          'p05_p50_p95_scores_in_sample':[percentile(s,i) for i in (5,50,95)],
          'strictly_beats_V7_count':sum(x<v7 for x in s),'ties_V7_count':s.count(v7),
          'rotation_single_best_count':sum(x['rotation_better']==0 and x['rotation_tied']==1 for x in rows)}
    print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))

if __name__=='__main__':
    ps=argparse.ArgumentParser(description=__doc__)
    ps.add_argument('exact_public_input_dir',type=Path)
    ps.add_argument('manual',type=Path)
    ps.add_argument('round33_sinhala',type=Path)
    q=ps.parse_args(); run(q.exact_public_input_dir,q.manual,q.round33_sinhala)

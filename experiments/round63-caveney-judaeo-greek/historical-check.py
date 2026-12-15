"""Verify recorded Oxford counts; optionally recompute from an acquired text TSV.
TSV (no header): chapter, verse, webLine, text. Keep one row per verse.
No Greek raw text is distributed in this program or required for receipt validation.
"""
import argparse
from collections import Counter
import csv
import json
import re
import unicodedata as ud

SHAPES = 'τισ τεσ ταισ τοισ τησ την τισν τεσν τουσ αυτουσ αυταισ'.split()
def word_shapes(s):
    # In the input page, Greek units are script runs; vowel breathings and
    # accent combinations are marks. Only letters contribute to shape.
    result, part = [], []
    for ch in ud.normalize('NFD', s):
        if ud.category(ch).startswith('L') and 'GREEK' in ud.name(ch,''):
            part.append(ch.casefold())
        elif not ud.category(ch).startswith('M') and part:
            result.append(''.join(part).replace('ς','σ'))
            part = []
    if part:
        result.append(''.join(part).replace('ς','σ'))
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument('receipt')
    p.add_argument('replay',nargs='?')
    a=p.parse_args()
    with open(a.receipt,encoding='utf-8') as f: data=json.load(f)
    rows={}
    total=0
    for sec in data['sections']:
        ch=sec['chapter']
        assert [(r['chapter'],r['verse']) for r in sec['rows']]==[(ch,i) for i in range(1,12)]
        assert sum(r['count'] for r in sec['rows'])==sec['section_tokens']=={2:177,4:262}[ch]
        found=Counter()
        for r in sec['rows']:
            key=(ch,r['verse'],r['webLine'])
            rows[key]=(r['count'],[(h['ordinal'],h['shape']) for h in r['hits']])
            for i,shape in rows[key][1]:
                assert 1<=i<=r['count'] and shape in SHAPES
                found[shape]+=1
        assert {s:found[s] for s in SHAPES}==sec['forms']
        assert found==(Counter() if ch==2 else Counter({'την':5}))
        total+=sec['section_tokens']
    assert len(rows)==22 and total==439
    print('Receipt: 22 MT-style verse rows; 439 Oxford Greek word shapes; την ×5; other 10 forms ×0.')
    if a.replay:
        got={}
        with open(a.replay,encoding='utf-8',newline='') as f:
            for c,v,l,s in csv.reader(f,delimiter='\t'):
                key=tuple(map(int,(c,v,l)))
                assert key in rows and key not in got,key
                w=word_shapes(s)
                got[key]=(len(w),[(i,x) for i,x in enumerate(w,1) if x in SHAPES])
        assert set(got)==set(rows),(len(got),len(rows))
        diffs={k:(rows[k],got[k]) for k in rows if rows[k]!=got[k]}
        assert not diffs,diffs
        print('Text replay: all verse counts and hit offsets identical.')
if __name__=='__main__': main()

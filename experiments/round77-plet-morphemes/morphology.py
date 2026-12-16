#!/usr/bin/env python3
"""Compositional spelling diagnostic on the printed lexical examples only."""
import csv
import sys
import unicodedata as U
from functools import reduce
from pathlib import Path

def base(s):
    return ''.join(c for c in U.normalize('NFC',s) if c.isalpha())
def common(x,y,reverse):
    if reverse:x,y=x[::-1],y[::-1]
    o=''
    for a,b in zip(x,y):
        if a!=b:break
        o+=a
    return o[::-1] if reverse else o

rows=list(csv.DictReader(open(sys.argv[1],encoding='utf-8'), delimiter='\t'))
sets={f:[r for r in rows if r['feature']==f] for f in ['suffix','prefix']}
with Path(sys.argv[2]).open('w',encoding='utf-8',newline='') as fout:
 w=csv.writer(fout,delimiter='\t',lineterminator='\n')
 w.writerow(['diagnostic','count_unit','denominator','count','observed_literal_or_scope'])
 for f, sel in sets.items():
    v=[base(r['arabic']) for r in sel]
    assert all(v)
    shared=reduce(lambda a,b:common(a,b,f=='suffix'),v)
    w.writerow([f+'_all_common','proposed source/Arabic pairs',len(v),len(set(v)),shared or 'empty'])
    for val in sorted({r['surface_status'] for r in sel}):
        w.writerow([f+'_surface','proposed source/Arabic pairs',len(v),sum(r['surface_status']==val for r in sel),val])
 sfx=sets['suffix']; calibration=[r for r in sfx if r['eva'] in {'daiin','okaiin'} and r['locus']=='f1r.4']
 c=reduce(lambda a,b:common(a,b,True), [base(r['arabic']) for r in calibration])
 rest=[r for r in sfx if r not in calibration]
 w.writerow(['f1r4 longest common suffix (calibration)','pairs',len(calibration),sum(base(r['arabic']).endswith(c) for r in calibration),c])
 w.writerow(['f1r1–3 observed in lexical table, rest','pairs; daraiin twice',len(rest),sum(base(r['arabic']).endswith(c) for r in rest),c])
 resttyp={r['eva'] for r in rest}
 w.writerow(['f1r1–3 observed in lexical table, types','EVA types; all spellings must fit',len(resttyp),sum(all(base(r['arabic']).endswith(c) for r in rest if r['eva']==t) for t in resttyp),c])

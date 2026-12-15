"""Compute adjudication from read-only manual observations (not OCR/line detection)."""
from pathlib import Path
import argparse, csv, hashlib, json

D=Path(__file__).resolve().parent
def read(n):
    with open(D/n, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f, delimiter='\t'))
def assess(r):
    ids = () if r['vertices_before_sign']=='-' else tuple(map(int,r['vertices_before_sign'].split(',')))
    steps = tuple((b-a)%12 for a,b in zip(ids,ids[1:]+ids[:1]))
    k = {'triangle':4,'quadrilateral':3,'hexagon':2}.get(r['closed_chord_polygon'])
    if ids:
        assert tuple(sorted(set(ids)))==ids and set(ids)<=set(range(12))
        assert len(ids)==len(r['approx_vertices_xy'].split(','))
        # Modular equality is unaffected by choice of first sign.
        for offset in range(12):
            assert tuple((b-a)%12 for a,b in zip([i+offset for i in ids],
                                                 [i+offset for i in ids[1:]+ids[:1]]))==steps
    passed = r['fixed_12_rim_slots']=='yes' and k and len(steps)==12//k and set(steps)=={k}
    return {'rim_units': None if r['rim_units']=='-' else int(r['rim_units']),
            'closed_mark':r['closed_chord_polygon'], 'cw_sign_steps':steps,
            'strict_geometry':bool(passed), 'observed_relation':r['internal_relation']}
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--images',type=Path,help='Optional directory with study plates and manifest named as in SOURCES.tsv')
    a=p.parse_args()
    if a.images:
        for row in read('SOURCES.tsv'):
            if row['sha256'] != '-':
                v=a.images/row['local_name']
                assert hashlib.sha256(v.read_bytes()).hexdigest()==row['sha256'],v
    obs=read('OBSERVATIONS.tsv')
    checks={r['object']:assess(r) for r in obs}
    byrole={rr:{'strict_pass':sum(checks[r['object']]['strict_geometry'] for r in obs if r['role']==rr),
                'observed_roundels':sum(r['role']==rr for r in obs)}
              for rr in ('calibration','transfer','negative','target')}
    assert byrole['transfer']=={'strict_pass':1,'observed_roundels':5}
    assert byrole['target']=={'strict_pass':0,'observed_roundels':3}
    assert checks['BAV110r-A']['cw_sign_steps']==(4,4,4)
    assert checks['BAV110r-B']['cw_sign_steps']==(4,3,3,2)
    print(json.dumps({'per_object':checks,'comparison':byrole,
                      'opportunities_for_same_chorded_rim_lexical_prediction_on_VMS':0},
                      sort_keys=True,indent=2))
if __name__=='__main__': main()

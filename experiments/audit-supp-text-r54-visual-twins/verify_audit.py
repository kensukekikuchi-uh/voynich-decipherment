#!/usr/bin/env python3
"""Numeric/figure-provenance validation; no code or image changes on source."""
import argparse,csv,json,math
from pathlib import Path
from hashlib import sha256
from PIL import Image
FP=10**15
PINS={
 '1006234':('89v (part)',(4204,3809),'b6b0dd8ba7cd316f3b09a8b156d1eed0eb36ad8ec9086b975969f4f8f7dd5406','f89v2 upper diagrams'),
 '1006235':('89v (part) and 90r',(7796,3761),'6aaa777945f288a8ba206921709292eaaf4ea972f9a0bb59cdf3040aaed3e15a','f89v1 on left of composite'),
 '1006246':('99r',(2702,3765),'f17eba5496a1b1d92f589c33ee9be256a379ec8d2bba3da1ebe2ff5a2e3e2901','f99r whole face')}
def sheet(p):
    with p.open() as f:return list(csv.DictReader(f,delimiter='\t'))
def write(p,h,r):
    with p.open('w',encoding='utf-8',newline='') as f:
        x=csv.writer(f,delimiter='\t',lineterminator='\n')
        x.writerow(h.split());x.writerows(r)
def check_counts(repo,base):
    m=repo/'round54-visual-twins'
    a=json.loads((m/'permutations.json').read_text())['rows']
    q=json.loads((m/'sensitivity.json').read_text())['aligned']['matched_115']['sensitivity']
    observed=sheet(base/'direct-ranks.tsv')
    lookup={(v['scenario'],v['metric']):v for v in observed}
    count=[]
    for i,key in enumerate(('original12','originalP11','originalP11_class','R115P11','R115P11_class')):
        e=(a+q)[i]
        for metric in ('rare','shared_terms','shared_stems'):
            x=lookup[key,metric];g=e[metric]
            for k in ('total','strict_above','tied','at_least'):
                assert int(x[k])==g['equal' if k=='tied' else k],(key,k)
            for k in ('maximum','minimum','observed'):
                if metric=='rare':assert abs(int(x[k])/FP-float(g[k]))<2e-13,(key,k)
                else:assert int(x[k])==g[k]
            d=dict((int(k),int(v)) for k,v in (i.split(':') for i in x['argmax_n_original_same_register'].split(',')))
            assert d=={int(k):v for k,v in g['n_max_by_n_correct_registers'].items()}
            assert sum(d.values())==g['n_max']
            for k,j in [('full_folio','folio_hit'),('exact','word_hit'),('stems','stem_hit'),('both','both_hit'),('both_incorrect','both_all_wrong')]:
                assert int(x[j])==e['hit_'+k]['count']
            count.append((key,metric,'all comparison, counts, min/maximum and optimum agreement histogram equal'))
    write(base/'direct-checks.tsv','scenario metric check',count)
    r=sheet(base/'literal-saturation.tsv')
    assert len(r)==8 and all(int(x['positive_terms'])==int(x['positive_stems'])==int(x['n_cells']) for x in r)
    assert all(int(x['total'])==int(x['word_hit'])==int(x['stem_hit'])==int(x['both_hit']) for x in observed)
    print('Direct enumeration matched original 3 branches and 2 original 115 sensitivity branches, 15 metrics; 4 new distinct branches.')

def photo_sources(repo,photos,base,p6234,p6235):
    cams=json.loads((repo/'calendar/yale-manifest.json').read_text())
    rows=[]
    for ref,(name,sz,dig,k) in PINS.items():
        p={'1006234':p6234,'1006235':p6235,'1006246':photos/'f99r.jpg'}[ref]
        y=next(c for c in cams['items'] if c['id'].rsplit('/',1)[1]==ref)
        assert (y['width'],y['height'])==Image.open(p).size==sz
        assert y['label']['none']==[name] and sha256(p.read_bytes()).hexdigest()==dig
        rows.append((ref,name,*sz,dig,k,y['items'][0]['items'][0]['body']['id']))
    write(base/'additional-photo-inputs.tsv','OID Yale_label w h sha256 statement url',rows)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('repo',type=Path);ap.add_argument('photos',type=Path)
    ap.add_argument('ref_1006234',type=Path);ap.add_argument('ref_1006235',type=Path)
    ap.add_argument('out',type=Path);a=ap.parse_args()
    check_counts(a.repo,a.out)
    photo_sources(a.repo,a.photos,a.out,a.ref_1006234,a.ref_1006235)

"""Replay numerical counts from manuscript observations; this is not automatic reading."""
import argparse, collections, csv, hashlib, json
from pathlib import Path
D=Path(__file__).resolve().parent
def read(n):
    with open(D/n, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f,delimiter='\t'))
def summarize(v):
    a=collections.Counter(r['assigned_caption'] for r in v)
    z=collections.Counter(r['lower_bounded_fill'] for r in v)
    def eligible(x):
        return x['assigned_caption'] in ('I','C') and x['adjacent_nonvessel'] in ('0','1')
    families=collections.Counter(r['shape'] for r in v if eligible(r))
    unique=sum(a[x] for x in ('I','C'))
    return dict(objects=len(v),caption_modes=dict(a),fill_observed=dict(z),
                I_or_C=unique, objects_in_fields_with_many_other_figures=sum(r['adjacent_nonvessel']=='2+' for r in v),
                candidates_without_other_figure_cluster=sum(families.values()),
                candidate_families=dict(families),
                fixed_full_group_pass=max(families.values(),default=0)>=3 and sum(families.values())==len(v),
                any_analogous_subgroup_at_least_three=max(families.values(),default=0)>=3)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--images',type=Path)
    a=p.parse_args()
    if a.images:
        for r in read('SOURCES.tsv'):
            if r['sha256']!='-':
                v=a.images/r['local_name']
                assert hashlib.sha256(v.read_bytes()).hexdigest()==r['sha256'],v
    obs=read('OBJECTS.tsv')
    assert len(obs)==len({(r['panel'],r['index']) for r in obs})==57
    grouped={k:summarize([r for r in obs if r['panel']==k]) for k in ('W','P','S','V88','V99','V102')}
    keep=[r for r in obs if r['panel'].startswith('V')]
    assert [grouped[k]['objects'] for k in grouped]==[20,20,8,3,4,2]
    assert [k for k in grouped if grouped[k]['fixed_full_group_pass']]==['W','P']
    assert grouped['S']['any_analogous_subgroup_at_least_three']
    conserv=[]
    for r in (x for x in obs if x['panel']=='S'):
        c=dict(r)
        if r['index'] in ('06','07','08'): c['assigned_caption']='?'
        conserv.append(c)
    explicit_letters=summarize(conserv)
    print(json.dumps({'per_panel':grouped,'voynich_combined':summarize(keep),
                      'S_if_faint_letterlike_bands_reserved':explicit_letters,
                      'same_physical_voynich_bifolio_groups':[('V88',),('V99','V102')],
                      'voynich_panels_eligible_for_state_word_transfer':0},
                     sort_keys=True,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

"""Independent check of pictorial bookkeeping. No OCR or lexical comparison."""
from collections import Counter, defaultdict
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re

D = Path(__file__).resolve().parent
ORIGINAL_MANIFEST = 'a2acf7b7db65befa594d1955599a3ec085707eeb410cec1c4c4ace319dead44f'
LOCKED_PLAN = 'a429c1c1faf00e5c5ac90c77e863f360e29b80a0d5bbb6b2e0c8fe0af4735cbd'
P_I_C = {'surface-clear', 'outer-ruled-slot', 'outer-row-register'}

def sha(p, algorithm='sha256'):
    return hashlib.new(algorithm, p.read_bytes()).hexdigest()

def tsv(name):
    with (D/name).open(newline='',encoding='utf8') as f:
        return list(csv.DictReader(f,delimiter='\t'))

def compare_original(o):
    mf=o/'SHA256SUMS'
    assert sha(mf)==ORIGINAL_MANIFEST
    for rec in mf.read_text().splitlines():
        expected,path=rec.split(maxsplit=1)
        assert sha(o/path)==expected,path
    assert sha(o/'PLAN.md')==LOCKED_PLAN

def raw_results(raw):
    sources=[s for s in tsv('SOURCES.tsv') if s['sha256']!='-']
    for s in sources:
        assert sha(raw/s['local_name'])==s['sha256'],s['local_name']
    manifest=json.loads((raw/'W-manifest.json').read_bytes())
    canvases=manifest['items']
    item=canvases[86]
    assert len(canvases)==154 and item['label']=={'none':['42r']}
    assert item['id'].endswith('b19684915_ms_49_0087.JP2')
    fitz_html=(raw/'S-page.html').read_text()
    fitz_name='ms-251-f44r-201302-mfj22-mas-0009-edit.jpg'
    assert re.search(r'data-img-src\s*=\s*"[^"]+'+re.escape(fitz_name)+r'"',fitz_html)
    p_sha1=sha(raw/'P.jpg','sha1')
    assert p_sha1=='73fe8993687e11dc7b1b0d0a6b4f396cefedc64f'
    return dict(verified_source_artifacts=len(sources), W_source_canvas_count=len(canvases),
                W_source_canvas_ordinal=87, W_source_folio='42r',
                Fitz_caption_image_filename=fitz_name, P_Commons_current_sha1=p_sha1)

def count(rows, *, shelf_bands=False, nearby_edits=False, ignore_plant_figures=False, exactly_one=False):
    candidates=[]
    for row in rows:
        mode=row['mark_location']
        anchor = (mode in P_I_C or (shelf_bands and mode=='surface-band-only')
                  or (nearby_edits and mode=='outside-near-unfixed'))
        if exactly_one and row['inscription_loci']!='1':
            anchor=False
        if not ignore_plant_figures and row['adjacent_other_figures']=='2+':
            anchor=False
        if anchor:
            candidates.append(row)
    shapes=Counter(r['shape_family'] for r in candidates)
    n=max(shapes.values(),default=0)
    return dict(candidate_units=len(candidates),largest_same_shape_set=n,
                complete_panel_pass=(n>=3 and len(candidates)==len(rows)),
                whole_panel_same_shape_also_required_pass=(n>=3 and n==len(rows)),
                any_analogue_subgroup_pass=n>=3)

def summarize(rows):
    phys=[r for r in rows if r['mark_location']=='surface-clear']
    anchors=[r for r in rows if r['mark_location'] in P_I_C]
    return {'objects':len(rows), 'mark_location':dict(Counter(r['mark_location'] for r in rows)),
            'full_field_other_figures_gt1':sum(r['adjacent_other_figures']=='2+' for r in rows),
            'same_body_lower_color':dict(Counter(r['lower_separate_color'] for r in rows)),
            'physical_outer_or_clear_surface_units':len(anchors),
            'objects_with_clear_surface_mark':len(phys),
            'clear_surface_loci':sum(int(r['inscription_loci']) for r in phys),
            'objects_with_exactly_one_clear_surface_locus':sum(r['inscription_loci']=='1' for r in phys),
            'strict_one_locus_and_no_figures':count(rows,exactly_one=True),
            'physical_caption_presence_and_no_figures':count(rows),
            'if_figure_restriction_removed':count(rows,ignore_plant_figures=True),
            'if_white_bands_count_as_physical_marks':count(rows,shelf_bands=True),
            'if_editor_nearby_candidates_are_admitted_but_figures_unchanged':count(rows,nearby_edits=True)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--original',type=Path)
    p.add_argument('--raw',type=Path)
    a=p.parse_args()
    if a.original:
        compare_original(a.original)
    rows=tsv('OBSERVATIONS.tsv')
    assert len(rows)==len({(r['panel'],r['object_id']) for r in rows})==57
    by=defaultdict(list)
    for row in rows:
        by[row['panel']].append(row)
    assert [len(by[k]) for k in ('W','P','S','V88','V99','V102')]==[20,20,8,3,4,2]
    stats={panel:summarize(r) for panel,r in by.items()}
    v_panels=['V88','V99','V102']
    ves=[r for key in v_panels for r in by[key]]
    eligible=[p for p in v_panels if stats[p]['strict_one_locus_and_no_figures']['complete_panel_pass']]
    joint=summarize(ves)
    assert joint['same_body_lower_color']=={'0':8,'?':1}
    assert joint['objects_with_clear_surface_mark']==6
    assert joint['clear_surface_loci']==7 and joint['objects_with_exactly_one_clear_surface_locus']==5
    assert joint['full_field_other_figures_gt1']==8
    assert not eligible
    out={'original_frozen_sha256_of_manifest':ORIGINAL_MANIFEST,
         'per_panel':stats, 'voynich_combined_physical_only':joint,
         'target_eligible_for_lexical':eligible,
         'lexical_trials_actually_run':0,'lexical_accuracy':None,
         'target_physical_bifolio_groups':[['V88'],['V99','V102']]}
    if a.raw:
        out['raw_fingerprints']=raw_results(a.raw)
    print(json.dumps(out, sort_keys=True, indent=2))

if __name__=='__main__':
    main()

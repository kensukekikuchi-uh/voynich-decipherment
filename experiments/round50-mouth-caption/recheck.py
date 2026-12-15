#!/usr/bin/env python3
"""Check deterministic decision logic from frozen *observations* (not image recognition).
Optional --images PATH checks raw hashes/bounds via local Pillow, and reconstructs
pixel data of the derived M2 display from the published tiles into memory.
"""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import csv
import json

P = Path(__file__).resolve().parent

def read_tsv(n):
    with (P / n).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def gates(r):
    mouth = r['head_at_contact'] == r['lips_around_human'] == '1'
    tail = r['seam_free_tail'] == '1' and r['head_at_contact'] == '0'
    return {'mouth': mouth, 'tail': tail}

def main():
    cmd = ArgumentParser()
    cmd.add_argument('--images',type=Path)
    o = cmd.parse_args()
    lock = (P / 'PLAN-LOCK').read_text().split()[0]
    assert digest(P / 'PLAN.md') == lock
    obs = read_tsv('observations.tsv')
    src = read_tsv('sources.tsv')
    tiles = read_tsv('tiles.tsv')
    by_id = {r['id']: r for r in obs}
    by_file = {r['filename']: r for r in src}
    assert len(by_id) == len(obs) == 10
    assert set(by_id) == {'V1','VA','VB','VC','J1','J2','J3','JC','M1','M2'}
    columns = ('head_at_contact','lips_around_human','seam_free_tail','vessel','mixed_gender_pair_of_viewers')
    for r in obs:
        assert all(r[c] in '01?' for c in columns)
        assert r['strict_name_slot'] in '01?-'
        x0,y0,x1,y1 = [int(z) for z in r['area_xyxy'].split(',')]
        pic = by_file[r['input']]
        assert 0 <= x0 < x1 <= int(pic['width'])
        assert 0 <= y0 < y1 <= int(pic['height'])
    if o.images:
        from PIL import Image
        for r in src:
            path = o.images / r['filename']
            with Image.open(path) as img:
                img.load()
                assert img.size == (int(r['width']),int(r['height'])), path
            assert digest(path) == r['sha256'], path
        mosaic = Image.new('RGB',(750,382))
        for r in tiles:
            path = o.images / r['filename']
            assert digest(path) == r['sha256'], path
            with Image.open(path) as tile:
                mosaic.paste(tile,(256*int(r['x']),256*int(r['y'])))
        assert len(tiles) == 6
        with Image.open(o.images/'m2.png') as img:
            assert mosaic.tobytes() == img.convert('RGB').tobytes()
    passed = {k: [r['id'] for r in obs if gates(r)[k]] for k in ('mouth','tail')}
    candidate = by_id['V1']
    classes = [k for k,v in gates(candidate).items() if v]
    holds = ['VA','VB']
    # Both independent criteria fail at discovery. Do not invent a VMS locator or token.
    no_slot = candidate['strict_name_slot'] == '0'
    assert not classes and no_slot
    assert all(not any(gates(by_id[i]).values()) for i in holds)
    print(json.dumps({
        'n_located_visual_rows': len(obs),
        'distinct_visual_inputs': len({r['input'] for r in obs}),
        'supplemental_provenance_inputs': sorted(set(by_file) - {r['input'] for r in obs}),
        'passes_fixed_visual_class': passed,
        'candidate_classes': classes,
        'candidate_strict_name_slots': 0,
        'known_mouth_comparator_strict_local_labels': [r['id'] for r in obs if r['role']=='mouth_comparator' and r['strict_name_slot']=='1'],
        'geometry_held_leaves_reviewed': [by_id[i]['input'] for i in holds],
        'same_class_held_leaves': None,
        'lexical_registration': 'not-entered-no-unique-local-image-class-or-subject-slot',
        'registered_tok': None,
        'literal_held_attempts': 0,
        'literal_match_rate': None,
        'morphology_forced_to_mouth_would_register': not no_slot,
        'vms_text_transcriptions_queried': False,
    },ensure_ascii=False,indent=2))

if __name__ == '__main__':
    main()

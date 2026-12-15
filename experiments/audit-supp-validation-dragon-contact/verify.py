#!/usr/bin/env python3
"""Independent mechanical checks of R73. No image classification is done in code."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import re

NAMES={'ZL3b':'ZL3b-n.txt','IT2a':'IT2a-n.txt','RF1b':'RF1b-e.txt','VT0e':'VT0e-n.txt'}
FACES=('f25v','f43v','f55v','f102r2')

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def ivt(file):
    out={f:{} for f in FACES}
    for row in file.read_text(encoding='latin1').splitlines():
        head, delim, content=row.partition('>')
        if not delim or not head.startswith('<f') or ',' not in head:
            continue
        locus,role=head[1:].split(',',1)
        folio, dot, counter=locus.rpartition('.')
        if folio not in out:
            continue
        assert dot=='.' and counter.isdigit()
        assert locus not in out[folio] and len(role)>1 and role[0] in ('@','+','*')
        out[folio][locus]=(role[1:],content.strip())
    assert all(out.values())
    return {
        f:{'roles':dict(Counter(x[0] for x in places.values())),
           'plant_fragment_labels':{
                origin:re.sub(r'<![^>]*>','',x[1]).strip()
                for origin,x in places.items() if x[0]=='Lf'
           }} for f,places in out.items()
    }, {i:out['f25v'][i][1] for i in ('f25v.6','f25v.7')}

def strict(item):
    desired=(('animal_one','yes'),('mouth_leaf','yes'),('root_contact','yes'),('root_is_body','no'))
    definite_mismatch=tuple(k for k,v in desired if item[k] not in ('?','yes_visual' if v=='yes' else v,v))
    unknown=tuple(k for k,v in desired if item[k]=='?')
    return {
        'known_mismatches':definite_mismatch, 'unknown_components':unknown,
        'result':('inconsistent' if definite_mismatch else 'unresolved' if unknown else 'compatible')
    }

def collect(root,sources):
    freeze=json.loads((root/'sources.json').read_text())
    verified={i['id']:sha(sources/i['file']) for i in freeze['content']}
    assert verified=={i['id']:i['sha256'] for i in freeze['content']}
    with (root/'observations.tsv').open(encoding='utf-8',newline='') as file:
        data={r['id']:r for r in csv.DictReader(file,delimiter='\t')}
    assert set(data)==set(FACES)
    combinations={face:strict(r) for face,r in data.items()}
    held=tuple(face for face,r in data.items() if r['set']=='heldout')
    d=tuple(face for face in held if data[face]['mouth_leaf']!='?')
    p=tuple(face for face in d if data[face]['mouth_leaf'].startswith('yes'))
    roles={}
    raw={}
    for alias,name in NAMES.items():
        roles[alias],raw[alias]=ivt(sources/name)
    a={k:v['anchor'] for k,v in data.items() if v['anchor']=='A'}
    orig=json.loads((root/'results.json').read_text())
    assert roles==orig['transcription_roles']
    assert len(held)==orig['heldout_leaf_contact']['faces']
    assert len(d)==orig['heldout_leaf_contact']['decidable_at_evaluated_figure']
    assert len(p)==orig['heldout_leaf_contact']['yes_visual']
    assert tuple(f for f in held if f not in d)==tuple(orig['heldout_leaf_contact']['undecidable_faces'])
    assert {f:r['result'] for f,r in combinations.items()}==orig['fixed_strict_contact_vector']
    assert [f for f in a if f not in held]==orig['lexical_transfer']['anchors_A_discovery']
    assert [f for f in a if f in held]==orig['lexical_transfer']['anchors_A_heldout']
    missing=tuple(i['id'] for i in freeze['unavailable_primary'] if i['stage']=='main_external_comparison')
    return {'input_bytes_verified':verified, 'roles':roles, 'strict_vector':combinations,
            'heldout_faces':held,'decidable_mouth_at_frozen_outline':d,'mouth_leaf_positive':p,
            'pictures_no_A_in_frozen_ledger':tuple(k for k in FACES if k not in a),
            'eligible_across_leaf_lexical_predictions':0,
            'f25v_selected_raw_prose':raw,
            'mnhn_historical_leaf_images_missing_in_frozen_pack':missing}

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('frozen',type=Path)
    cli.add_argument('inputs',type=Path)
    args=cli.parse_args()
    print(json.dumps(collect(args.frozen,args.inputs),sort_keys=True,ensure_ascii=False,indent=2))

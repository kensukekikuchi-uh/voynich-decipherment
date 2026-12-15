"""Independent counts from hand-classified objects, not vision, OCR, or decoding.

With --raw, check the six source hashes and manuscript manifest; inspect pixel
components on the documented detail using Pillow. The pigment test is a crop
illustration selected after visual review, not a universal join detection rule.
"""
from pathlib import Path
from collections import defaultdict
from itertools import product
from math import dist
import argparse
import csv
import hashlib
import json

D = Path(__file__).resolve().parent
ORIGINAL_SUM = '8a538ad6aaec1ab660efdaef75b1937946a9e37900fc674b0634a8ebd2b20d34'
NAMES = 'Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces'.split()
WINDOW = (285, 662, 407, 746)
THRESHOLDS = [(15,15), (20,20), (26,25), (32,30), (38,35)]

def sh(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def tsv(name):
    with (D / name).open(newline='', encoding='utf8') as f:
        return list(csv.DictReader(f, delimiter='\t'))

def check_original(root):
    m = root / 'SHA256SUMS'
    assert sh(m) == ORIGINAL_SUM
    for line in m.read_text().splitlines():
        expected, path = line.split(maxsplit=1)
        assert sh(root/path.strip()) == expected, path

def indices(text):
    return () if text == '-' else tuple(map(int, text.split(',')))

def intervals(points):
    v = sorted(points)
    return [(b-a) % 12 for a,b in zip(v, v[1:] + v[:1])]

def all_frames(points):
    return [intervals({(s*p+r) % 12 for p in points})
            for s,r in product((1,-1),range(12))]

def regular(points):
    xs = intervals(points)
    return len(xs) in (3,4,6) and all(x == 12//len(xs) for x in xs)

def per_mode(rows, key):
    return [r['object'] for r in rows
            if r[key] == 'yes' and r['section_count'] == '12'
            and regular(indices(r['candidate_boundaries']))]

def pigment(raw):
    from PIL import Image
    im=Image.open(raw/'110r.jpg').convert('RGB')
    x0,y0,x1,y1=WINDOW
    pixels={(x,y):im.getpixel((x,y)) for x in range(x0,x1) for y in range(y0,y1)}
    measures=[]
    neighbors=[(x,y) for x,y in product((-1,0,1), repeat=2) if x or y]
    for dg,db in THRESHOLDS:
        left={xy for xy,(r,g,b) in pixels.items() if r-g>=dg and r-b>=db and g<165}
        parts=[]
        while left:
            todo=[left.pop()]
            part=set(todo)
            while todo:
                x,y=todo.pop()
                for dx,dy in neighbors:
                    p=(x+dx,y+dy)
                    if p in left:
                        left.remove(p)
                        part.add(p)
                        todo.append(p)
            parts.append(part)
        seeds=((328,677),(390,723))
        targets=[min(parts,key=lambda c:min(dist(p,q) for p in c)) for q in seeds]
        p1,p2=targets
        dd,a,b=min((dist(a,b),a,b) for a in p1 for b in p2)
        measures.append({'r_minus_g_min':dg,'r_minus_b_min':db,
                         'same_8_neighbor_component':p1==p2,
                         'closest_color_pixels_xy':[a,b],
                         'distance_px':round(dd,2)})
    return {'color_definition':'8-neighbor component within crop; RGB G<165 and stated differences; not an ink identity test',
            'crop_xyxy':WINDOW,'measures':measures}

def verify_raw(raw):
    for rec in tsv('SOURCES.tsv'):
        if rec['sha256']!='-':
            assert sh(raw/rec['local_name'])==rec['sha256'], rec['local_name']
    manifest=json.loads((raw/'bav.manifest.json').read_bytes())
    c=manifest['sequences'][0]['canvases']
    all_canvases={r['@id'].split('/')[-1]:r['label'] for r in c}
    output={x:all_canvases[x] for x in ('p0127','p0225','p0245')}
    assert manifest['label']=='Pal.lat.1370' and len(c)==390
    assert output=={'p0127':'51r','p0225':'100r','p0245':'110r'}
    return {'width':c[126]['width'],'height':c[126]['height'],
            'folio_label_from_canvas':output, 'manifest_label':manifest['label'],
            'canvas_count':len(c),'verified_raw_files':6,
            'A_local_color_component_sensitivity':pigment(raw)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--raw',type=Path)
    p.add_argument('--original',type=Path)
    args=p.parse_args()
    if args.original:
        check_original(args.original)
    rows=tsv('INDEPENDENT.tsv')
    roles=defaultdict(list)
    for row in rows:
        roles[row['role']].append(row)
    a,b=rows[2:4]
    av,bv=(indices(r['candidate_boundaries']) for r in (a,b))
    a_steps,b_steps=(intervals(i) for i in (av,bv))
    af,bf=(all_frames(i) for i in (av,bv))
    after,before=([NAMES[(n+o)%12] for n in av] for o in (0,-1))
    target_rim=[int(r['section_count']) for r in roles['target']]
    nearest=per_mode(roles['transfer'],'nearest_boundary_cycle')
    literal=per_mode(roles['transfer'],'literal_colored_cycle')
    yes=per_mode(roles['target'],'nearest_boundary_cycle')
    assert a_steps == [4,4,4] and b_steps == [4,3,3,2]
    assert target_rim == [12,16,8] and not yes and not literal and nearest==['BAV110r-A']
    out={
        'source_frozen_sha256_of_manifest': ORIGINAL_SUM,
        'calibration':{'calendar_roundels_on_100r':len(roles['calibration']),
                       'eligible_known_aspect_figures_on_100r':0,
                       'f100r_to_f110r_independent_calibration_transfer':False},
        'near_neighbor_control':{'f51r':len(roles['negative']), 'eligible':0},
        'f110r':{'sign_roundels':len(roles['transfer']),
                 'positive_if_grouped_by_rim_boundary':nearest,
                 'positive_if_literal_colored_continuity_required':literal,
                 'no_positive_confirmed_under_literal_mode_does_not_resolve_unclear_C':True,
                 'A_endpoint_steps':a_steps, 'B_endpoint_steps':b_steps,
                 'A_D12_frames_uniform':sum(len(set(v))==1 for v in af),
                 'B_D12_frames_uniform':sum(len(set(v))==1 for v in bf),
                 'A_boundary_following_names':after,
                 'A_boundary_preceding_names':before},
        'vms':{'target_panels':len(roles['target']),'distinct_folio_numbers':2,
               'distinct_bifolia':1,'outer_section_counts':target_rim,
               'eligible_chorded_rim_panels':yes,
               'f68v2_radial_text_loci_not_outer_cells':12,
               'lexical_status':'not attempted; precondition unmet',
               'lexical_tests_executed':0,'lexical_accuracy':None},
    }
    if args.raw:
        out['raw_supplement']=verify_raw(args.raw)
    print(json.dumps(out,sort_keys=True,indent=2))

if __name__=='__main__':
    main()

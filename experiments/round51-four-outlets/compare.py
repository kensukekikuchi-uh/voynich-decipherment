#!/usr/bin/env python3
"""Check preregistered physical gates and geometry sensitivities from manual annotation.
No image glyph reading, historical translation or label semantics are automated.
"""
import argparse,hashlib,itertools,json,math,csv
from pathlib import Path
D=Path(__file__).resolve().parent

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dist(x,y):
    return math.hypot(max(x[0]-y[2],y[0]-x[2],0),max(x[1]-y[3],y[1]-x[3],0))
def dist_to(t,m,trace):
    return min([dist(t['box'],m['rim'])]+[dist(t['box'],[x,y,x,y])for x,y in m['trace'] if trace])

def order_options(q):
    return {tuple(s[k:]+s[:k]) for s in (q,q[::-1]) for k in range(len(q))}

p=argparse.ArgumentParser();p.add_argument('--images',type=Path);args=p.parse_args()
assert digest(D/'PLAN.md')==(D/'PLAN-LOCK').read_text().split()[0]
with (D/'sources.tsv').open(newline='') as f: sources=list(csv.DictReader(f,delimiter='\t'))
if args.images:
    from PIL import Image
    for row in sources:
        q=args.images/row['file']
        assert digest(q)==row['sha256'],q
        with Image.open(q) as im:
            im.load()
            assert im.size==(int(row['width']),int(row['height'])),q
x=json.loads((D/'geometry.json').read_text());c=x['candidate'];ms=c['mouths'];ls=c['candidate_strings']
assert all(0<=m['rim'][0]<m['rim'][2]<=c['size'][0] for m in ms)
explicit=[m['id']for m in ms if m['kind']=='branch' and m['emits']]
open_but_no_jet=[m['id']for m in ms if m['kind']=='branch' and not m['emits']]
term=[m['id']for m in ms if m['kind']=='figure_terminal']

def sensitivity(include_trace):
    a=[]
    for l in ls:
        v=sorted((dist_to(l,m,include_trace),m['id'],m['rim'][2]-m['rim'][0]) for m in ms)
        (best, name, width),(next_d,next_id,_) = v[:2]
        a.append({'tag':l['id'],'nearest':name,'approx_ink_box_gap':round(best,2),
             'second':next_id,'second_gap':round(next_d,2),'mouth_width':width,
             'screen_distance_ok':best<=width and next_d-best>=width/4})
    return a

# Geometry screen only: does not prove a scribal tag association. Manually recoded visible borders
# and very faint painted marks are a measurement uncertainty, not a confidence interval.
withtrace=sensitivity(True);rimsonly=sensitivity(False)
def candidate_matrix(rows):
    return {k:[v['tag']for v in rows if v['nearest']==k and v['screen_distance_ok']]for k in explicit}
def cover(m):
    choices=[v+[None]for v in m.values()]
    return max((len(t)for x in itertools.product(*choices)
              if len(t:=[z for z in x if z is not None])==len(set(t))),default=0)
matA,matB=candidate_matrix(withtrace),candidate_matrix(rimsonly)
assert cover({'a':['A'],'b':['B'],'c':['C'],'d':['D']})==4
assert cover({'a':['A'],'b':['B'],'c':['C'],'d':['A']})==3
assert cover(matA)<4 and cover(matB)<4
e2=next(m for m in ms if m['id']=='E2'); e2_w=e2['rim'][2]-e2['rim'][0]
pretags=[{'tag':l['id'],'distance_to_E2_with_trace':round(dist_to(l,e2,True),2)}for l in ls]
assert [v['tag']for v in pretags if v['distance_to_E2_with_trace']<=e2_w]==['S2']
assert next(v for v in withtrace if v['tag']=='S2')['nearest']=='E1'
assert not c['strict_local_four_named_slots'] and x['lexical_registration'] is None
A=x['q13_proposed_order_left_to_right']; W=x['historic_element_classes_known_octads']
answer={'active_downward_branches':explicit,'open_branch_without_emission':open_but_no_jet,'figure_terminals':term,
 'approx_number_of_downward_emissions':len(explicit),'drawing_mouths_total':len(ms),
 'tag_geometry_inferred_from_manual_bounding_boxes_and_sampled_strokes':{'with_traces':withtrace,'rims_only_sensitivity':rimsonly,'E2_candidates':pretags},
 'distance_screen_candidates':{'with_traces':matA,'rim_only':matB},
 'distance_screen_one_to_one_maximum':{'with_traces':cover(matA),'rim_only':cover(matB)},
 'geometry_held_leaves':[{'file':h['file'],'class':h['class']}for h in x['held']],
 'walters_clockwise_order_can_rotate_or_reflect_to_q13_claim':{k:tuple(A)in order_options(v) for k,v in W.items()},
 'f77r_fixed_lexical_transfer':'not-entered','literal_trials':0,'literal_match_rate':None,'results_no_meaning_inferred':True}
print(json.dumps(answer,ensure_ascii=False,indent=2))

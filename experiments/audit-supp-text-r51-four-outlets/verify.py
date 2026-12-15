"""Independent audit of manual geometry, not automatic image interpretation."""
import hashlib, itertools, json, math, pathlib, sys
base=pathlib.Path(sys.argv[1])/'round51-four-outlets'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(base/'SHA256SUMS')=='48021c633d5393c370bcbd7908448b9e678c2b7c7ed7d1844549bc54f439bd7c'
doc=json.loads((base/'geometry.json').read_text())
c=doc['candidate']
R0=json.loads((base/'results.json').read_text())
W,H=c['size']
def vb(b):
    x0,y0,x1,y1=b
    assert 0<=x0<x1<=W and 0<=y0<y1<=H
for m in c['mouths']:
    vb(m['rim'])
    assert all(0<=x<W and 0<=y<H for x,y in m['trace'])
for r in c['candidate_strings']+c['whole_label_or_prose']:vb(r['box'])
for page in doc['held']:
    x0,y0,x1,y1=page['region_xyxy']
    assert 0<=x0<x1<=page['size'][0] and 0<=y0<y1<=page['size'][1]
region=c['primary_region_xyxy']
vb(region)
outlets={m['id']:m for m in c['mouths']}
strings={r['id']:r['box'] for r in c['candidate_strings']}
active={id for id,m in outlets.items() if m['kind']=='branch' and m['emits']}
assert active=={'E1','E2','E4','E5'} and len(outlets)==7 and len(strings)==8
assert len([m for m in outlets.values() if m['kind']=='branch'])==5
assert len([m for m in outlets.values() if m['kind']=='figure_terminal'])==2
def point_rect(a,b):
    x,y=a
    return math.hypot(max(0,b[0]-x,x-b[2]),max(0,b[1]-y,y-b[3]))
def rect_rect(a,b):
    return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def corners(b):
    return [(b[i],b[j]) for i in (0,2) for j in (1,3)]
def point_seg(z,a,b):
    ux,uy=b[0]-a[0],b[1]-a[1]
    if not (ux or uy):return math.dist(z,a)
    t=min(1,max(0,((z[0]-a[0])*ux+(z[1]-a[1])*uy)/(ux*ux+uy*uy)))
    return math.dist(z,(a[0]+t*ux,a[1]+t*uy))
def clip(a,b,r):
    low,high=0.,1.
    for j in (0,1):
        d=b[j]-a[j]
        if d==0:
            if not r[j]<=a[j]<=r[j+2]:return False
        else:
            u,v=sorted(((r[j]-a[j])/d,(r[j+2]-a[j])/d))
            low=max(low,u)
            high=min(high,v)
            if low>high:return False
    return True
def rect_segment(r,a,b):
    if clip(a,b,r):return 0.
    return min(point_rect(a,r),point_rect(b,r),*(point_seg(z,a,b) for z in corners(r)))
def chains(m):
    p=m['trace']
    # Do not interpolate across E1's three branches or across visibly dotted gaps.
    if m['id']=='E1':return [p[:4],p[4:8],p[8:]]
    if m['id']=='E2':return [p[:5],p[5:6],p[6:]]
    if m['id']=='E5':return [p[:-1],p[-1:]]
    return [p] if p else []
def distance(l,m,mode,extent):
    r=m['rim']
    d=rect_rect(l,r)
    xs=chains(m)
    if extent is not None and m['id']=='E1':
        ref=xs[-1]
        # Diagnostic truncation only, and one extent at +1 px; not a new stroke trace.
        part=[x for x in ref if x[0]<extent]
        xs=[*xs[:-1],part+[(extent,411)]]
    if mode in {'points','segments'}:
        d=min([d]+[point_rect(a,l) for q in xs for a in q])
    if mode=='segments':
        d=min([d]+[rect_segment(l,a,b) for q in xs for a,b in zip(q,q[1:])])
    return d
def judge(mode,margin=.25,extent=None):
    ass={k:[] for k in sorted(active)}
    details={}
    for name,l in strings.items():
        v=sorted((distance(l,m,mode,extent),id,m['rim'][2]-m['rim'][0]) for id,m in outlets.items())
        (d,k,w),(e,z,_)=v[:2]
        verdict=d<=w and (e-d)>=w*margin
        details[name]={'nearest':k,'d':round(d,4),'other':z,'d_other':round(e,4),
                       'width':w,'advantage_above_threshold':round(e-d-w*margin,4),
                       'passes_distance_only':verdict}
        if verdict and k in active:ass[k].append(name)
    max_n=max(len(x) for u in itertools.product(*([None]+q for q in ass.values()))
      if len(x:=[k for k in u if k is not None])==len(set(x)))
    return {'max_one_to_one':max_n,'active_candidates':ass,'points':details}
T={mode:judge(mode) for mode in ('points','segments','rims')}
assert T['points']['active_candidates']==R0['distance_screen_candidates']['with_traces']
assert T['rims']['active_candidates']==R0['distance_screen_candidates']['rim_only']
assert all(v['max_one_to_one']==2 for v in T.values())
extents={}
for end in [766,779,780,797,810,812,813,814]:
    c=judge('points',extent=end)
    extents[str(end)]={'S2':c['points']['S2'],'max_one_to_one':c['max_one_to_one']}
thresh={}
for m,mode in itertools.product((0.,.125,.25,.375,.5),('points','segments','rims')):
    j=judge(mode,margin=m)
    thresh[(f'{m:.3f}/{mode}')]=j['max_one_to_one']
src=doc['historic_element_classes_known_octads']
claim=tuple(doc['q13_proposed_order_left_to_right'])
def rotations(v):
 return {tuple(u[i:]+u[:i]) for u in [v,v[::-1]] for i in range(4)}
opts={k:[len(rotations(v)),claim in rotations(v)] for k,v in src.items()}
assert all(i==[8,False] for i in opts.values())
print(json.dumps({
 'mouths_total':len(outlets),'intermediate_mouths':5,'secure_outside_traces':sorted(active),
 'blank_intermediate':'E3','figure_terminals':['T0','T6'],'isolated_ink_groups':len(strings),
 'R51_replay_points_rims_and_audit_segments':T,
 'perturbation_E1_right_tip_x_only':extents,'threshold_sensitivity':thresh,
 'clockwise_mirrored_order_options_and_match':opts,
 'qualifying_held_geometry':sum(k['class']!='not-matching' for k in doc['held']),
 'lexical_trials':R0['literal_trials'],'literal_match_rate':R0['literal_match_rate'],
},indent=2))

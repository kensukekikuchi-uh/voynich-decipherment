"""Frozen middle-exterior-band probe. See HOLDOUT-f70r1.md for fit/hold separation."""
from field_audit import *
from math import atan2,degrees,radians,sin,cos
CENTER_70=(4085,1741)
def derive():
    d=geobox('f70r1')
    valid_rays={}
    rejected={}
    for i in range(4,13):
        zone=[]
        for w in d[i]['words']:
            b=w[2]
            xy=physical(b,CENTER_70)
            if xy and 500<=xy[1]<=900 and max(b[2]-b[0],b[3]-b[1])<=300:zone.append((xy,w))
        if not zone:
            rejected[i]='no credible radial position'
            continue
        xy,w=zip(*zone)
        angles,rad=zip(*xy)
        u=degrees(atan2(sum(sin(radians(a)) for a in angles),sum(cos(radians(a)) for a in angles)))%360
        if max(arc_distance(a,u) for a in angles)>8 or len(zone)!=len(d[i]['words']):
            rejected[i]='partially misregistered radial line'
            continue
        valid_rays[i]=(u,w)
    assert list(valid_rays)==list(range(6,13)),list(valid_rays)
    return d,valid_rays,rejected
def eligible(w,edition):
    x=w[edition]
    if not x or x.startswith('~') or not valid(x):return None
    g=compact(x)
    return g if len(g)>=4 else None
def run_angular(d,rays,rejected,edition):
    ring=[]
    for w in d[3]['words']:
        if w[2] is None:continue
        a,r=physical(w[2],CENTER_70)
        z=eligible(w,edition)
        if z:ring.append((a,z))
    query={i:[k for w in words if (k:=eligible(w,edition))] for i,(_,words) in rays.items()}
    n_ray_category=sum(bool(x) for x in query.values())
    t=[]
    for sign,phase in product((1,-1),range(360)):
        cells=defaultdict(list)
        for a,w in ring:
            b=(sign*a+phase)%360
            z=[n for n,(arg,g) in rays.items() if arc_distance(arg,b)<=12]
            if len(z)==1:cells[z[0]].append(w)
        pairs=0;sim=0;exact=0;n_fields=0
        for n,x in query.items():
            y=cells[n]
            if x and y:
                pairs+=len(x);n_fields+=1
                sim+=sum(max(similarity(p,k) for k in y) for p in x)
                exact+=sum(p in y for p in x)
        t.append(dict(direction=sign,phase=phase,n_caption_tokens=pairs,usable_fields=n_fields,
                      similarity=sim/pairs if pairs else None,exact=exact))
    a=t[0]
    pos=[x for x in t if x['similarity'] is not None]
    same=[x for x in pos if x['n_caption_tokens']==a['n_caption_tokens']]
    best=max(pos,key=lambda q:q['similarity'])
    def q(x):return x['similarity']>=a['similarity']-1e-9
    passed_enough=a['usable_fields']>=6
    return dict(edition=edition,eligible_exterior_axes={str(n):round(v[0],4) for n,v in rays.items()},excluded=rejected,
      n_lexical_ring_words=len(ring),eligible_label_groups_prior_to_pairing=n_ray_category,
      test_status='eligible' if passed_enough else 'coverage below six-ray minimum; diagnostic only',
      physical=a,best_any=best,
      comparable_phase_count=len(pos),phase_ge_physical=sum(map(q,pos)),
      same_n_tokens_phases=len(same),phase_ge_physical_same_n=sum(map(q,same)),
      phase_and_reflection_comparisons=t)
if __name__=='__main__':
    D,A,R=derive()
    out={str(i):run_angular(D,A,R,i) for i in [3,4,5]}
    record('fresh-f70r1.json',out)
    for k,d in out.items():
        print(k,d['test_status'],d['physical'],d['best_any'],d['phase_ge_physical'],d['comparable_phase_count'],
              d['phase_ge_physical_same_n'],d['same_n_tokens_phases'])

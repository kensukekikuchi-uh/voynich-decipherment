"""Post-score audit of f67r1 near-spelling association. Same physical ring kept intact."""
from field_audit import *
def evaluate_groups(f,w,columns):
    family=[]
    for e in columns:
        for rings in [(5,),(6,),(7,),(5,6,7)]:
            g=held(f,rings,w,e)
            for code in ['raw','compact']:
                a=normalize(g['label_tokens'],code,4);b=normalize(g['proximal_annulus_tokens'],code,4)
                N=len(a);i=np.arange(N)
                c=np.array([[len(x) if y else 0 for y in b] for x in a])
                s=np.array([[sum(max(similarity(p,q) for q in y) for p in x) if y else 0 for y in b] for x in a])
                # Use same random phase relocation of complete heading packets for
                # every ring and metric, so the family max references matched nulls.
                rng=np.random.default_rng(SEED)
                ps=rng.permuted(np.tile(i,(4999,1)),axis=1)
                pm=np.vstack([i,ps])
                hit=s[i,pm].sum(axis=1);count=c[i,pm].sum(axis=1)
                raw=np.divide(hit,count,out=np.zeros_like(hit),where=count>0)
                z0=raw[0]
                z_null=raw[1:]
                z=(raw-z_null.mean())/(z_null.std() if z_null.std() else 1)
                held_j=[(float((hit[0]-s[k,k])/(count[0]-c[k,k])) if count[0]>c[k,k] else None) for k in i]
                family.append(dict(edition=e,rings=rings,alphabet=code,nearby_pairs=int(count[0]),score=z0,standardized=z[0],
                    leave_one_sector_scores=held_j,sector_mean=[float(s[k,k]/c[k,k]) if c[k,k]>0 else None for k in i],
                    raw_shuffle_ge=int((z_null>=z0-1e-9).sum()),z=z.tolist()))
    return family
def eval_angular(f='f67r1',rings=(6,),edition=3,width=12,unit='compact',step=1):
    # Post-score angular contour samples, preserve native direction/relative
    # positions of the entire annulus and caption packets. No fit to circle text.
    B,K,_=headings_of_held(f,rings,edition)
    c=CENTER[f];around=[]
    for ring in rings:
        for w in B[ring]['words']:
            z=physical(w[2],c)
            if not z or not w[edition] or not valid(w[edition]):continue
            v=(compact(w[edition]) if unit=='compact' else w[edition])
            if len(v)<4:continue
            around.append((z[0],v))
    Q=[]
    for n,theta in K.items():
        a=[w[edition] for w in B[n]['words'] if w[edition] and valid(w[edition])]
        a=[(compact(w) if unit=='compact' else w) for w in a]
        a=[w for w in a if len(w)>=4]
        Q.append((n,theta,a))
    center=np.array([t for n,t,w in Q])
    angles=[]
    for sign,phase in product((1,-1),range(0,360,step)):
        coeff=defaultdict(list)
        for arg,v in around:
            b=(phase+sign*arg)%360
            q=np.argmin([arc_distance(b,t) for t in center])
            if arc_distance(b,center[q])<=width and sum(arc_distance(b,t)<=width for t in center)==1:
                coeff[q].append(v)
        hit=0.;N=0
        for j,(n,t,x) in enumerate(Q):
            y=coeff.get(j,[])
            if not y:continue
            hit+=sum(max(similarity(a,b) for b in y) for a in x);N+=len(x)
        angles.append((sign,phase,hit,N,hit/N if N else None))
    a=angles[0]
    good=[p for p in angles if p[4] is not None]
    matched=[p for p in good if p[3]==a[3]]
    rank=sum(p[4]>=a[4]-1.e-9 for p in good)
    best=max(good,key=lambda p:p[4])
    return dict(rings=rings,edition=edition,width=width,unit=unit,physical=list(a),n=len(good),
                n_ge=rank,n_same_denominator=len(matched),n_ge_same_denominator=sum(p[4]>=a[4]-1.e-9 for p in matched),best=best,
                best_by_same_denominator=max(matched,key=lambda p:p[4]))
if __name__=='__main__':
    panels={}
    for w in (8,12,16):
        F=evaluate_groups('f67r1',w,[3,4,5])
        z=np.max(np.array([x['z'] for x in F]),axis=0)
        Y={}
        for x in F:
            a=x.pop('z')
            x['family_ge_standardized']=int((z[1:]>=a[0]-1e-9).sum())
            Y[f'{x["edition"]}/{",".join(map(str,x["rings"]))}/{x["alphabet"]}']=x
        panels[w]=Y
    Z=[eval_angular(rings=r,edition=e,width=w) for r,e,w in product([(6,),(5,6,7)],[3,4,5],[12,16])]
    record('auxiliary.json',dict(family_tests_per_window=panels,angular_order_preserving=Z,warning='Post-score probe of within-page spell similarity. Family adjusted across rings/editions/unit definitions per window and preserves shared spatial grouping; ± degree shifts retain annulus order but are dependent placements.'))
    for w,q in panels.items():
        print(w,[(k,round(x['score'],4),x['raw_shuffle_ge'],x['family_ge_standardized']) for k,x in q.items() if '/6/' in k])
    for a in Z:
        print(a['rings'],a['edition'],a['width'],a['physical'],a['best'],(a['n_ge'],a['n']), (a['n_ge_same_denominator'],a['n_same_denominator']))

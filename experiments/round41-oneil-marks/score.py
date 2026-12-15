"""Compute every reported angular test from the three locked visual calls.
Integer sweep; no network or calls to any proprietary model are required.
"""
import sys,json,math,hashlib
from bisect import bisect_left
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
U=24000                 # ticks per degree
L=45*U; W=8*L           # rotation period and full circumference
def signed(z):
    return (z+W//2)%W-W//2
def checks():
    for doc in ['LOCK','IMAGES','CALLS']:
        for row in (P/doc).read_text().splitlines():
            h,p=row.split()
            if doc=='IMAGES' and p.startswith('panel') and not (P/p).exists():
                continue
            assert hashlib.sha256((P/p).read_bytes()).hexdigest()==h,(doc,p)
    layout=json.loads((P/'layout.json').read_text())
    assert Counter(q['kind'] for q in layout)=={'outer':24,'positive':4,'distractor':2}
    # Adjacent clipped strip edges have a 4° overlap, giving exactly a
    # complete 360° domain after the 2° buffers are dropped per side.
    cs=sorted(round(q['center']*U) for q in layout if q['kind']=='outer')
    assert all((cs[(i+1)%24]-cs[i])%W==15*U for i in range(24))
    return layout
def interpret(name,layout):
    seen={}
    for line in (P/(name+'.txt')).read_text().splitlines():
        sp=line.split();j=int(sp[0])
        assert j not in seen and sp[1:]
        seen[j]=[] if sp[1:]==['-'] else [(int(v.rstrip('?')),v.endswith('?')) for v in sp[1:]]
    assert sorted(seen)==list(range(1,31))
    cal=[];outer=[]
    for j,q in enumerate(layout,1):
        if q['kind']!='outer':
            target=q.get('x',228)
            x=[v for v,b in seen[j] if not b and abs(v-target)<=36]
            y=[v for v,b in seen[j] if abs(v-target)<=36]
            cal.append(dict(id=j,kind=q['kind'],x=target,strict=x,inclusive=y))
            continue
        for x,amb in seen[j]:
            assert 0<=x<=456
            a=(round(q['center']*U)+(x-228)*1000)%W
            rad=a/U*math.pi/180
            ax=1741+1120*math.sin(rad);ay=1443-1120*math.cos(rad)
            alt=round(math.degrees(math.atan2(ax-1731,1457-ay))*U)%W
            outer.append((name,j,x,amb,a,alt))
    return dict(strict=sum(bool(d['strict']) for d in cal if d['kind']=='positive'),
                inclusive=sum(bool(d['inclusive']) for d in cal if d['kind']=='positive'),detail=cal),outer
def countat(a,p,h):
    # sorted angles, repeated, shifted to avoid wrap. p is in doubled ticks.
    # h full ticks, so all closed intervals also test the endpoints exactly.
    return sum(a[bisect_left(a,p+2*i*L-2*h)]<=p+2*i*L+2*h for i in range(8))
def doubled(a):
    return sorted(2*x+w for x in a for w in (-2*W,0,2*W))
def sweep(a,h):
    assert a and 0<h<L//2
    b=doubled(a)
    # The endpoints of each target arc modulo 45° are independent of
    # target index. Ties (coincident start/end) affect only the maximum.
    v=sorted({0,L}|{(x+i)%L for x in a for i in (-h,h)})
    hist=[0]*9
    for lo,hi in zip(v,v[1:]):
        hist[countat(b,lo+hi,h)]+=hi-lo
    assert sum(hist)==L
    maxclosed=max(countat(b,2*t,h) for t in v[:-1])
    assert max(i for i,c in enumerate(hist) if c)<=maxclosed
    true=countat(b,0,h)
    return dict(observed=true,max_closed=maxclosed,
        total_ticks=L,hist_ticks=hist,as_many_ticks=sum(hist[true:]),fraction=sum(hist[true:])/L)
def tolerance(a):
    # Work in half-ticks. g(p) = max_i distance(p+45i,A) is continuous
    # piecewise linear on the circle of phases; slopes +/- 1. All vertices
    # satisfy 2p = x+y (mod 45), including cusps (x=y). It is sufficient
    # to enumerate both roots for every pair, and the origin.
    b=doubled(a)
    def radius(p):
        ans=0
        for i in range(8):
            target=p+2*i*L
            j=bisect_left(b,target)
            ans=max(ans,min(b[j]-target,target-b[j-1]))
        return ans
    phases={0}|{(x+y+c)%(2*L) for x in a for y in a for c in (0,L)}
    val,phase=min((radius(p),p) for p in phases)
    return dict(native_degrees=radius(0)/(2*U),best_degrees=val/(2*U),
                phase_at_best=phase/(2*U),any_reuse_possible=(val>=L))
def test():
    control={}
    for n in (8,7):
        a=[(i*L+(-1)**i*U)%W for i in range(n)]
        t=sweep(a,2*U); k=tolerance(a)
        assert t['observed']==t['max_closed']==n and t['hist_ticks'][n]==2*U
        assert k['best_degrees']==(1 if n==8 else 22.5)
        if n==8:
            # Both endpoints at the same phase; zero angular measure.
            r=sweep(a,U)
            assert r['max_closed']==8 and r['hist_ticks'][8]==0
        control[str(n)]=dict(sweep=t,radius=k)
    # Compare to exact point and open interval brute force on 1° grids.
    import random
    rng=random.Random(57)
    for n in [1,2,5,8,13,27,50]:
        a=[U*i for i in rng.sample(range(360),n)]
        def z(p):
            return [min(abs(signed(x-p-i*L)) for x in a) for i in range(8)]
        rows=[z(j*(U//2)) for j in range(90)]
        assert tolerance(a)['best_degrees']==min(max(t) for t in rows)/U
        for h in [1,2,3,5]:
            c=[sum(d<=h*U for d in row) for row in rows]
            sw=sweep(a,h*U)
            assert sw['hist_ticks']==[U*c[1::2].count(k) for k in range(9)]
            assert sw['max_closed']==max(c) and sw['observed']==c[0]
    return control
def evaluate(rows,alt):
    angles={};scores={}
    for name,j,x,amb,a,b in rows:
        k=b if alt else a
        angles.setdefault(k,[]).append('%s%02d:%s%s'%(name,j,x,'?' if amb else ''))
    a=sorted(angles)
    assert a
    nearest=[]
    for i in range(8):
        r=i*L
        u=min(a,key=lambda z:abs(signed(z-r)))
        d=signed(u-r)/U
        nearest.append(dict(target=45*i,angle=u/U,delta=d,from_x=angles[u],
            slighthit=abs(d)<=(5 if i in (5,7) else 2)))
    sweeps={str(h):sweep(a,h*U) for h in (1,2,3,5)}
    for h,q in sweeps.items():
        assert sum(abs(k['delta'])<=int(h) for k in nearest)==q['observed']
    t=tolerance(a)
    return dict(n_readings=len(rows),n_distinct_positions=len(a),
                observed_unequal=sum(int(k['slighthit']) for k in nearest),
                sweeps=sweeps,nearest=nearest,tolerance=t)
def trial():
    q=checks();control=test();names='ABC';raw=[];cal={}
    for k in names:
        d,v=interpret(k,q)
        cal[k]=d;raw.extend(v)
    scores={}
    for group in ('A','B','C','AC','ABC'):
        for inc in (0,1):
            for buffered in (0,1):
                rows=[v for v in raw if v[0] in group and (inc or not v[3]) and (buffered or 48<=v[2]<408)]
                for alt in (0,1):
                    key=group+('_all' if inc else '_strict')+('_wide' if buffered else '_main')+('_alt' if alt else '_native')
                    scores[key]=evaluate(rows,alt)
    return dict(controls=control,calibration=cal,
                points_columns=['reader','slot','x','uncertain','tick_native','tick_alternate'],
                ticks_per_degree=U,outer_points=raw,scores=scores)
if __name__=='__main__':
    print(json.dumps(trial(),indent=1,ensure_ascii=False))

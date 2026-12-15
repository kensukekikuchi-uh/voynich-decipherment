"""Independent calculation from frozen round41 input calls and layout; no source code runs."""
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import argparse,json,math
U=48000
W=360*U
P=45*U
H=U//24
DEGREES=list(range(0,360,45))

def signed(x):
    return (x+W//2)%W-W//2

def read(base):
    layout=json.loads((base/'layout.json').read_text())
    assert Counter(row['kind'] for row in layout)==dict(outer=24,positive=4,distractor=2)
    reads={}
    for name in 'ABC':
        read={}
        for line in (base/(name+'.txt')).read_text().splitlines():
            sid,*calls=line.split()
            read[int(sid)]=[{'x':int(v.rstrip('?')),'amb':v.endswith('?')} for v in calls if v!='-']
        assert set(read)==set(range(1,31))
        reads[name]=read
    return layout,reads

def points(layout,reads):
    pts=[]; controls=[]
    for s,q in enumerate(layout,1):
        if q['kind']!='outer':
            x0=float(q.get('x',228))
            controls.append(dict(slot=s,kind=q['kind'],x0=x0,readers={
                r:[dict(x=c['x'],amb=c['amb'],delta=round((c['x']-x0)/24,6),hit=abs(c['x']-x0)<=36)
                   for c in table[s]] for r,table in reads.items()}))
            continue
        t=int(Decimal(str(q['center'])).quantize(Decimal('0.001'))*U)
        for r,table in reads.items():
            for c in table[s]:
                x=c['x']; assert 0<=x<=456
                angle=(t+(x-228)*H)%W
                # Main horizontal coverage is one 15 degree sector; reading overlaps do not create additional trial directions.
                d=angle/U
                a=math.radians(d)
                X=1741+1120*math.sin(a);Y=1443-1120*math.cos(a)
                alt_d=math.degrees(math.atan2(X-1731,1457-Y))
                alt=2*int((Decimal(str(alt_d))*Decimal(U//2)).to_integral_value(rounding=ROUND_HALF_UP))%W
                pts.append(dict(reader=r,slot=s,x=x,amb=c['amb'],clip=not(48<=x<408),
                                n=angle,z=alt,tag='%s%02d:%d%s'%(r,s,x,'?' if c['amb'] else '')))
    return pts,controls

def window_counts(marks,h):
    # Rather than evaluating the package's midpoint candidates, add/subtract intervals for each specific ray.
    # Domain phase[0,45); 360 degree wraps allowed. Sweep retains closed endpoints even if no open interval covers them.
    m=set(marks); starts={0:[0]*8,P:[0]*8}; stops={0:[0]*8,P:[0]*8}; rank=[0]*8
    hist=[0]*9; maximum=0
    for j,k in enumerate(range(0,W,P)):
        for a in m:
            for shift in (-W,0,W):
                lo=a+shift-k-h;hi=a+shift-k+h
                if lo>P or hi<0:
                    continue
                lo=max(0,lo);hi=min(hi,P)
                starts.setdefault(lo,[0]*8)[j]+=1
                stops.setdefault(hi,[0]*8)[j]+=1
    last=0
    for phase in sorted(set(starts)|set(stops)):
        hist[sum(n>0 for n in rank)]+=phase-last
        for j,d in enumerate(starts.get(phase,())): rank[j]+=d
        maximum=max(maximum,sum(n>0 for n in rank))
        for j,d in enumerate(stops.get(phase,())): rank[j]-=d
        assert min(rank)>=0
        last=phase
    assert sum(hist)==P and max(rank)==0
    return hist,maximum

def solve(marks):
    hist0=[]
    radii=[min(abs(signed(a-i*U)) for a in marks) for i in DEGREES]
    lo=-1; hi=W//2
    while lo+1<hi:
        c=(lo+hi)//2
        if window_counts(marks,c)[1]==8:
            hi=c
        else:
            lo=c
    for width in [1,2,3,5]:
        t=width*U
        fixed=sum(n<=t for n in radii)
        hist,maximum=window_counts(marks,t)
        hist0.append(dict(w=width,fixed=fixed,max=maximum,hist_ticks=hist,phase_frac=sum(hist[fixed:])/P))
    unequal=sum(n<=w*U for n,w in zip(radii,[2,2,2,2,2,5,2,5]))
    return dict(fixed_radius=max(radii)/U,best_radius=hi/U,sweeps=hist0,unequal=unequal)

def controls_json(controls):
    return dict(
      measured=controls,
      positive={r:{'strict':sum(any(a['hit'] and not a['amb'] for a in v['readers'][r])
                                  for v in controls if v['kind']=='positive'),
                   'inclusive':sum(any(a['hit'] for a in v['readers'][r])
                                   for v in controls if v['kind']=='positive'),
                   'distractor_near':sum(any(a['hit'] for a in v['readers'][r])
                                         for v in controls if v['kind']=='distractor'),
                   'distractor_any':sum(bool(v['readers'][r]) for v in controls if v['kind']=='distractor')}
                for r in 'ABC'})

def run(base):
    layout,reads=read(base)
    pts,controls=points(layout,reads)
    out={}
    conditions=[('clear_cropped',False,False),('clear_wide',False,True),
                ('uncertain_cropped',True,False),('uncertain_wide',True,True)]
    original=json.loads((base/'results.json').read_text())
    nr=0
    for origin in ['n','z']:
        o=out.setdefault(origin,{})
        for group in ['A','B','C','AB','AC','BC','ABC']:
            g=o.setdefault(group,{})
            for kind,inc,wide in conditions:
                chosen=[q for q in pts if q['reader'] in group and (inc or not q['amb']) and (wide or not q['clip'])]
                coords=set(p[origin] for p in chosen)
                test=solve(sorted(coords))
                detail=[]
                for a in DEGREES:
                    nearby=sorted(chosen,key=lambda p:(abs(signed(p[origin]-a*U)),p[origin],p['tag']))
                    row={'d':a}
                    row['nearest']=[(p['tag'],signed(p[origin]-a*U)/U) for p in nearby if abs(signed(p[origin]-a*U))==abs(signed(nearby[0][origin]-a*U))]
                    for w in [2,5]:
                        row['within'+str(w)]=[(p['tag'],signed(p[origin]-a*U)/U) for p in nearby if abs(signed(p[origin]-a*U))<=w*U]
                    detail.append(row)
                test.update(num_reports=len(chosen),num_locations=len(coords),directions=detail)
                # Each author's phase measure uses half as many integer units per degree.
                if group in 'A B C AC ABC'.split():
                    rkey=group+('_all' if inc else '_strict')+('_wide' if wide else '_main')+('_native' if origin=='n' else '_alt')
                    robj=original['scores'][rkey]
                    assert (len(chosen),len(coords),test['unequal'])==(robj['n_readings'],robj['n_distinct_positions'],robj['observed_unequal'])
                    assert abs(test['fixed_radius']-robj['tolerance']['native_degrees'])<1e-9
                    assert abs(test['best_radius']-robj['tolerance']['best_degrees'])<1e-9
                    for val in test['sweeps']:
                        orig=robj['sweeps'][str(val['w'])]
                        assert val['fixed']==orig['observed'] and val['max']==orig['max_closed']
                        assert val['hist_ticks']==[2*t for t in orig['hist_ticks']]
                        assert abs(val['phase_frac']-orig['fraction'])<1e-9
                    nr+=1
                g[kind]=test
    for n in [7,8]:
        coords=[(j*P+((-1)**j)*U)%W for j in range(n)]
        proof=solve(coords)
        assert proof['best_radius']==(22.5 if n==7 else 1.0)
        assert proof['sweeps'][1]['fixed']==proof['sweeps'][1]['max']==n
        assert proof['sweeps'][1]['hist_ticks'][n]==2*U
    return dict(independently_matched_configurations=nr,readers_by_candidate_class=out,calibration=controls_json(controls))

def compact(out):
    data=out['readers_by_candidate_class']
    print('Matched configurations',out['independently_matched_configurations'])
    print('Calibration',out['calibration']['positive'])
    for origin in ['n','z']:
        for g in sorted(data[origin],key=lambda k:(len(k),k)):
            for mode,a in data[origin][g].items():
                fixed=[p['fixed'] for p in a['sweeps']]
                maxima=[p['max'] for p in a['sweeps']]
                frac=[round(p['phase_frac'],6) for p in a['sweeps']]
                near=' '.join('%d:%s/%+.3f'%(d['d'],d['nearest'][0][0],d['nearest'][0][1]) for d in a['directions'])
                print(origin,g,mode,a['num_reports'],a['num_locations'],fixed,maxima,frac,'unequal',a['unequal'],'rad',a['fixed_radius'],a['best_radius'],near)
    for mode in ['clear_cropped','uncertain_cropped','uncertain_wide']:
        union=data['n']['ABC'][mode]
        for w in [2,5]:
            print('SUPPORT',mode,w,[(d['d'],''.join(sorted({p[0][0] for p in d['within'+str(w)]}))) for d in union['directions']])
    for d in data['n']['ABC']['uncertain_wide']['directions']:
        print('DETAIL',d)

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('base',type=Path)
    arg.add_argument('--compact',action='store_true')
    args=arg.parse_args()
    out=run(args.base)
    if args.compact:
        compact(out)
    else:
        print(json.dumps(out,ensure_ascii=False,indent=1,sort_keys=True))
if __name__=='__main__':
    main()


#!/usr/bin/env python3
"""Independent catalogue, additive equivalence and selected-position diagnostics."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
import json
import math
import random
import re
import string

FILES={'ZL':'m47fixzl.txt','IT':'IT2a-n.txt','VT':'VT0e-n.txt','RF':'RF1b-e.txt'}
FACES=['f68r1','f68r2','f68r3']
STARS=('Capella','Pollux','Betelgeuse')
DIV=257
ALPH=string.ascii_lowercase


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def a1z(s):
    return sum(ALPH.index(k)+1 for k in s.lower() if k in ALPH)%DIV


def catalogue(p):
    all_rows={}
    for i,r in enumerate(p.read_text().splitlines()[13:464],14):
        # IAU 2022-04-04 header is fixed width. These are ASCII fields.
        # Parse separately from tail-relative column indexing in the original.
        name=r[:18].strip(); mag=r[80:86].strip(); band=r[86:89].strip()
        xy=[float(r[103:114].strip()),float(r[114:125].strip())]
        assert name not in all_rows and 0<=xy[0]<360 and -90<=xy[1]<=90
        all_rows[name]=(i, None if mag=='_' else Decimal(mag), band, *xy)
    assert len(all_rows)==451
    return all_rows


def labels(p):
    each={}
    for i,r in enumerate(p.read_text(encoding='latin1').splitlines(),1):
        if not r.startswith(tuple('<'+f+'.' for f in FACES)):
            continue
        head,__,text=r[1:].partition('>')
        locus,__,kind=head.partition(',')
        site,index=locus.split('.')
        if kind[1:] not in {'La','Ls'}:
            continue
        s=re.sub(r'<([^>]+)>',lambda m:' ' if m[1] in {'-','~'} else '',text).strip()
        s=re.sub(r'\[([^\[\]:]+):[^\[\]]+\]',r'\1',s).translate(str.maketrans('','','{}!\','))
        there=[q for q in re.split(r'[.\s]+',s) if q]
        cell=a1z(''.join(there)) if there and all(re.fullmatch('[a-z]+',q) for q in there) else None
        assert locus not in each
        each[locus]=dict(ln=i,kind=kind[1:],words=there,cell=cell)
    return each


def sky_angle(a,b):
    # Haversine rather than acos(dot).
    ra,dec,rb,db=map(math.radians,(*a,*b))
    h=math.sin((db-dec)/2)**2+math.cos(dec)*math.cos(db)*math.sin((rb-ra)/2)**2
    return math.degrees(2*math.asin(math.sqrt(min(1.,max(0.,h)))))


def geometry(points, catalogue, old):
    names=[r['star'] for r in points['selected']]
    sep=[sky_angle(catalogue[a][3:5],catalogue[b][3:5]) for a,b in combinations(names,2)]
    assert [round(x,4) for x in sep]==old['spherical_deg']
    vs=[x/max(sep) for x in sep]
    changes={}
    for p in ('P','Q'):
        img=[r[p] for r in points['selected']]
        ll=[math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in combinations(img,2)]
        sc=[r/max(ll) for r in ll]
        tol=.10
        # Reorder only the same published stars; no candidate search in the catalogue.
        minmax=min(max(abs(x-y) for x,y in zip(sc,alt)) for alt in permutations(vs))
        diff=[abs(x-y) for x,y in zip(sc,vs)]
        assert [round(x,5) for x in sc]==old['diagram'][p]['scaled']
        drift=20
        best_short=(min(ll)+2*drift)/(max(ll)-2*drift)
        min_drift_px=(max(ll)*(min(vs)-tol)-min(ll))/(2*(1+min(vs)-tol))
        changes[p]=dict(ratios=[round(x,6) for x in sc],fixed_max_error=round(max(diff),6),
                         every_permutation_worst_case_at_least=round(minmax,6),
                         short_to_long_ratio_upper_at_20px_per_center=round(best_short,6),
                         min_center_uncertainty_needed_for_short_to_long_within_point1_px=round(min_drift_px,3))
    return dict(great_circle_degrees=[round(x,6) for x in sep],spherical_ratios=[round(x,6) for x in vs],
                readers=changes)


def permutations_diagnostic(rows,pools,original):
    profiles=[Counter(''.join(r['words'])) for r in rows.values()]
    profiles=[tuple((ALPH.index(v),c) for v,c in sorted(x.items())) for x in profiles]
    lens={m:Counter({i:len(v) for i,v in pool.items()}) for m,pool in pools.items()}
    v0=tuple(range(1,27))
    def apply(numbers):
        return [sum(numbers[i]*n for i,n in a)%DIV for a in profiles]
    def stats(vals,pool):
        n=Counter(pool[c] for c in vals)
        return len(vals)-n[0], n[1]
    rng=random.Random(541215)
    null={m:(Counter(),Counter()) for m in pools}
    for _ in range(99999):
        num=list(v0);rng.shuffle(num); a=apply(num)
        for m,ns in null.items():
            for counter,k in zip(ns,stats(a,lens[m])):
                counter[k]+=1
    out={}
    for m,stats0 in null.items():
        out[m]=[]
        for cc,k in zip(stats0,stats(apply(v0),lens[m])):
            greater=sum(n for x,n in cc.items() if x>=k)
            out[m].append(dict(observed=k,mean=round(sum(q*n for q,n in cc.items())/99999,5),
                              p_plus_one=(greater+1)/100000))
        assert all(z=={k:orig[k] for k in z} for z,orig in zip(out[m],original[str(m)]))
    return out


def swaps(rows,anchors,pool):
    # A swap leaves each anchor intact iff the two letters' counts in that anchor match.
    c=[Counter(w) for w in anchors]
    used=set(''.join(anchors))
    n=Counter();flat={}
    seen_before=[r['cell'] for r in rows.values()]
    for a,b in combinations(ALPH,2):
        trans=str.maketrans(a+b,b+a)
        hold=all(aa[a]==aa[b] for aa in c)
        assert hold==all(a1z(w)==a1z(w.translate(trans)) for w in anchors)
        if not hold:continue
        if a not in used and b not in used:n['preserving_both_unused']+=1
        else:n['preserving_both_used_with_same_counts']+=1
        x=[a1z(''.join(r['words']).translate(trans)) for r in rows.values()]
        delta=sum(xi!=yi for xi,yi in zip(x,seen_before))
        n['preserving_total']+=1
        hits=sum(bool(pool.get(i)) for i in x)
        n['changed_other_cell']+=bool(delta)
        if a not in used and b not in used and delta:
            n['both_unused_changed_other_cell']+=1
        n['all28_hit']+=hits==len(x)
        if a+b=='fl':flat.update(n_without_loss=hits,changed=delta)
    return dict(tally=dict(n),f_l=flat)


def inspect_support(d):
    t=(d/'m54text.html').read_text()
    main=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t))
    assert '29 on f68r1' in main and 'Seventeen of f68r1' in main
    assert all(k in main for k in (*STARS,'mod 257','EVA'))
    a={}
    for name in ['m54norm','m54table','m54structure2.json','m54voynich_87.json']:
        j=json.loads((d/name).read_text())
        if name=='m54table':
            a[name]={'cells':len(j),'exact_three_names_in_cell_wordlists':{
              z:sum(z.upper() in [s.upper() for s in e['words']] for e in j.values()) for z in STARS}}
        else:
            a[name]={'top_fields_or_record_count':list(j) if isinstance(j,dict) else len(j)}
    return a


def main():
    p=ArgumentParser(); p.add_argument('data',type=Path);p.add_argument('frozen',type=Path); q=p.parse_args()
    d,src=q.data,q.frozen
    for f,meta in json.loads((src/'sources.json').read_text()).items():
        assert digest(d/f)==meta['sha256']
    C=catalogue(d/'m54mm')
    charts={r:labels(d/f) for r,f in FILES.items()}
    primary={k:r for k,r in charts['ZL'].items() if k.startswith('f68r1.') and r['kind']=='Ls' and r['cell'] is not None}
    P=json.loads((src/'POSITIONS.json').read_text())
    prior=json.loads((src/'results.json').read_text())
    wanted={r['loc']:(r['word'],r['star']) for r in P['selected']}
    assert list(star for w,star in wanted.values())==list(STARS) and len(primary)==28
    boundaries=-39.9125
    pools={}
    for limit in (6,3):
        z=defaultdict(list)
        for name, (_,m,b,ra,dec) in C.items():
            if b=='V' and m is not None and m<=limit and dec>boundaries:
                z[a1z(name)].append(name)
        pools[limit]=z
        assert sum(map(len,z.values()))==prior['IAU'][str(limit)]['stars']
    name_anchors={}
    for loc,(word,star) in wanted.items():
        v=a1z(word)
        assert primary[loc]['cell']==v==a1z(star)
        plates={name:r[loc]['cell'] for name,r in charts.items()}
        assert plates=={name:data[2] for name,data in prior['examples'][star]['plates'].items()}
        name_anchors[loc]=dict(primary_cell=v,by_edition=plates,
                               without_reordering={m:pool[v] for m,pool in pools.items()})
    charts_count={}
    for ed,x in charts.items():
        charts_count[ed]={}
        for f in FACES:
            entries={k:r for k,r in x.items() if k.startswith(f+'.') and r['kind']=='Ls'}
            valid={k:r for k,r in entries.items() if r['cell'] is not None}
            options={m:Counter(len(z[r['cell']]) if r['cell'] in z else 0 for r in valid.values()) for m,z in pools.items()}
            charts_count[ed][f]=dict(original=len(entries),eligible=len(valid),by_limit={m:[len(valid)-c[0],c[1]] for m,c in options.items()})
            for m,n in charts_count[ed][f]['by_limit'].items():
                assert n==prior['summary'][ed+' '+f][str(m)]['hit_and_singular']
    swap=swaps(primary,[w for w,_ in wanted.values()],pools[6])
    assert swap['tally']['both_unused_changed_other_cell']==len(prior['swaps'])
    sky=geometry(P,C,prior['geometry'])
    old_names={a:a1z(a) for a,b in P['old']}
    summary=dict(IAU={'catalog':len(C),'eligible_n':{m:sum(map(len,x.values())) for m,x in pools.items()},
                      'occupied':{m:len(x) for m,x in pools.items()},
                      'valid_v_band_n':sum(b=='V' and m is not None for ln,m,b,ra,dec in C.values())},
                 fixed_anchors=name_anchors,charts=charts_count,
                 changed_reading_okeor_cell=a1z('okeor'),
                 changed_reading_okeor_options=pools[6][a1z('okeor')],
                 comparator_cell_50={k:' '.join(r['words']) for k,r in charts['ZL'].items() if r['cell']==50 and r['kind']=='Ls' and k not in wanted},
                 in_f68r3_not_Ls={k:r['kind'] for k,r in charts['ZL'].items() if k.startswith('f68r3.') and r['kind']!='Ls'},
                 anagram_10_35_equal=sorted(primary['f68r1.10']['words'][0])==sorted(primary['f68r1.35']['words'][0]),
                 old_name_cells=old_names,key_swap=swap,
                 null=permutations_diagnostic(primary,pools,prior['null']),geometry=sky,
                 public_support=inspect_support(d))
    print(json.dumps(summary,ensure_ascii=False,sort_keys=True,indent=2))


if __name__=='__main__':
    main()

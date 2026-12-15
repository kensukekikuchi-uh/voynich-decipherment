#!/usr/bin/env python3
"""Independent frozen incidence/ordered-token and integer leaf-capacity audit."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
import json
from pathlib import Path
import re

ORIGINAL_SHA='2c18069ca8885da8f3c74b7742436b55ac07aea7395ee7e93782d381affc7e72'
REGISTER_SHA='d5bfe7afdc31d645dc17e973a43b0fd9e7faf7895a9615f4ad8e6cb4025bccd5'
EDITIONS={'ZL':'ZL3b-n.txt','IT':'calendar/IT2a-n.txt','RF':'calendar/RF1b-er.txt'}
MODES=('whole','pairRelaxed','embedded','unknown')
SIMPLE=re.compile(r'[a-z]+\Z').fullmatch

def load(path): return json.loads(path.read_text())
def checked(path,h):
    b=path.read_bytes()
    assert sha256(b).hexdigest()==h,path
    return b

def split_records(data):
    result=defaultdict(list)
    for ln in data.decode().splitlines():
        if not ln.startswith('<f'): continue
        id_,sep,tail=ln[1:].partition('>')
        z,comma,role=id_.partition(',')
        if not sep or not comma: continue
        face,dot,locus=z.partition('.')
        if not dot or not locus.isdecimal(): continue
        s=tail.strip().replace('<->','|').replace('<~>','|')
        s=re.sub('<[^>]+>','',s)
        result[face].append((int(locus),role[1:],s))
    return result

@dataclass(frozen=True)
class Interval:
    x: int
    y: int
    zone: tuple
    word: str

def intervals_for(rows):
    intervals=[]; cursor=0
    for i,(loc,role,s) in enumerate(rows):
        for zone,part in enumerate(s.split('|')):
            for runs in re.split(r'[.\s]+',part):
                atoms=tuple(t for t in runs.split(',') if t)
                # End coordinate stays fixed; all ways of extending left are enumerated.
                for stop in range(1,len(atoms)+1):
                    w=''
                    for start in range(stop-1,-1,-1):
                        w=atoms[start]+w
                        intervals.append(Interval(cursor+start,cursor+stop,(i,zone),w))
                cursor+=len(atoms)
    return intervals

def hard_tokens(records):
    collected=defaultdict(set)
    for loc,kind,s in records:
        for w in re.split(r'[.\s|]+',s):
            if SIMPLE(w): collected[w].add(loc)
    return collected

def derive_targets(chart):
    tests={}
    for policy in ('narrow','wide'):
        stem=['L12','L12b']; root=['R04']
        if policy=='wide':
            stem+=['R12','R12b'];root+=['L04']
        seed=['L01','R01','R01b'];grow=['L07']
        for name,args in {'both2':[stem,root],'p636':[stem,seed,root],'p672':[stem,root,grow]}.items():
            tests[policy+'-'+name]=args
            tests[policy+'-'+name+'-rev']=args[::-1]
    return tests

def compile_cuttings(chart):
    singles=defaultdict(set); doubles=defaultdict(set)
    for role,variants in chart.items():
        for s in variants:
            if '.' in s: doubles[tuple(s.split('.'))].add(role)
            else: singles[s].add(role)
    return singles,doubles

def fit(rows, singles, doubles):
    edges=intervals_for(rows)
    bystart=defaultdict(list)
    for x in edges: bystart[x.x].append(x)
    d={mode:defaultdict(set)for mode in MODES}
    all_single_roles=set().union(*singles.values())
    def push(mode,items,a,b):
        for j in items:d[mode][j].add((a,b))
    for p in edges:
        a=p.word
        good=bool(SIMPLE(a))
        exact=singles.get(a,())
        for mode in ('whole','pairRelaxed'): push(mode,exact,p.x,p.y)
        if good:
            push('unknown',exact,p.x,p.y)
            push('embedded',(j for target,js in singles.items() if target in a for j in js),p.x,p.y)
        else:
            push('unknown',all_single_roles,p.x,p.y)
        for tail in bystart.get(p.y,()):
            b=tail.word
            good2=bool(SIMPLE(b))
            together=p.zone==tail.zone
            exactpair=doubles.get((a,b),())
            push('pairRelaxed',exactpair,p.x,tail.y)
            if together:push('whole',exactpair,p.x,tail.y)
            if good and good2:
                push('unknown',exactpair,p.x,tail.y)
                if together:
                    for (x,y), roles in doubles.items():
                        if a.endswith(x) and b.startswith(y):
                            push('embedded',roles,p.x,tail.y)
            else:
                for (x,y),roles in doubles.items():
                    if (not good or a==x) and (not good2 or b==y):
                        push('unknown',roles,p.x,tail.y)
    return d

def is_chain(roles, candidates):
    # Reachable finish states. Keep every reachable finish (not the production
    # matcher's selected path); original choices are not imported.
    states={0}
    for alternatives in roles:
        items=set().union(*(candidates.get(r,set()) for r in alternatives))
        if not items:return False
        low=min(states)
        states={stop for start,stop in items if start>=low}
        if not states:return False
    return True

def complete_counts(editions,bank,chart,original):
    test=derive_targets(chart)
    indexes=compile_cuttings(chart)
    src_inc=load(original/'incidence.json'); src_order=load(original/'order.json')
    inc={}; order={}; body={}; hard={}
    for ver,rows in editions.items():
        body[ver]={f:[row for row in rr if re.fullmatch(r'P[0-9].*',row[1])] for f,rr in rows.items() if f in bank}
        body[ver]={f:r for f,r in body[ver].items() if r}
        assert set(bank)-set(body[ver])=={'f57v','f65r'} and len(body[ver])==120
        hard[ver]={f:hard_tokens(rr) for f,rr in body[ver].items()}
        for name, sub in [('HerbP',body[ver]),('All',rows)]:
            for mode in MODES:
                inc[f'{name}-{mode}-{ver}']={}
                order[f'{name}-{mode}-{ver}']={}
            for face, rr in sub.items():
                for mode, matches in fit(rr,*indexes).items():
                    typ=f'{name}-{mode}-{ver}'
                    inc[typ][face]=sorted(matches)
                    order[typ][face]=sorted(s for s,r in test.items() if is_chain(r,matches))
    for scope in ('HerbP','All'):
        for mode in MODES:
            for full in (inc,order):
                key=f'{scope}-{mode}-Union'
                combined=defaultdict(set)
                for ver in editions:
                    for f,r in full[f'{scope}-{mode}-{ver}'].items():
                        combined[f].update(r)
                full[key]={f:sorted(r)for f,r in combined.items()}
    assert inc==src_inc and order==src_order
    return inc,order,body,hard

def class_id(s,k):
    return s[:3] if k==16 and s[1:3] in ('04','12','13') else s[1:3]

def leaf_id(f):
    # All register faces are recto/verso of unfolded numeric leaves.
    m=re.fullmatch(r'f([0-9]+)[rv]',f)
    assert m,f
    return m[1]

def stress(chart,hard,original):
    common={f:set.intersection(*(set(edition[f]) for edition in hard.values())) for f in hard['ZL']}
    groups=defaultdict(set)
    for c,forms in chart.items():
        groups[class_id(c,16)].update(w for w in forms if '.' not in w)
    occurrences={w:{f for f,here in common.items() if w in here} for forms in groups.values() for w in forms}
    eligible={role:sorted(w for w in forms if len({leaf_id(f)for f in occurrences[w]})>=4) for role,forms in groups.items()}
    assert sorted(g for g,words in eligible.items() if not words)==['R12','R13']
    witness=load(original/'hard-witness.json')
    faces=witness['faces']; chosen=witness['symbols']
    assert len({leaf_id(f) for f in faces})==len(faces)==12 and 'f9v' in faces
    assert len(set(chosen.values()))==len(chosen)==14 and set(chosen)=={r for r,w in eligible.items() if w}
    minimums={}
    for role,w in chosen.items():
        assert w in eligible[role]
        loci=set(faces)&occurrences[w]
        assert len(loci)>=4 and loci==set(witness['lines'][role])
        minimums[role]=len(loci)
        for f,ed in witness['lines'][role].items():
            for edition,i in ed.items():assert i in hard[edition][f][w]
    assert any(w in common['f9v'] for w in chosen.values())
    fixed=('06','10','11','L13','L04','R04')
    options=[]
    for labels in product(*(eligible[r] for r in fixed)):
        if len(set(labels))!=6:continue
        forced='f9v'
        # Retain only valid face-side alternatives. Maximum can be relaxed to
        # face capacity, followed separately by a count at distinct-leaf level.
        cap={f:len(set(labels)&raw) for f,raw in common.items() if f!='f9r'}
        cfor=[v for f,v in cap.items() if f!=forced]
        upper=cap[forced]+sum(sorted(cfor,reverse=True)[:10])
        leaf_best=defaultdict(int)
        for f,v in cap.items():
            if f!=forced:leaf_best[leaf_id(f)]=max(v,leaf_best[leaf_id(f)])
        c=dict(six=dict(zip(fixed,labels)),capacity_face_relaxed=upper,
               capacity_distinct_leaf=cap[forced]+sum(sorted(leaf_best.values(),reverse=True)[:10]))
        if upper>=24:
            # Four distinct triples, at most three contributing qotal doubles
            # or triples. A qotal singleton besides f9v must be selected. The
            # highest possible weight is then 1+1+4*3+5*2=24, hence every
            # survivor must use precisely those numbers of weighted faces.
            assert cap[forced]==1 and max(cap.values())==3 and 'qotal' in labels
            by=lambda score: {f for f,v in cap.items() if f!=forced and v==score}
            triples=by(3);doubles=by(2)
            qotal=occurrences['qotal']-{'f9r'}
            assert forced not in qotal and len(qotal&(triples|doubles))==3
            assert len(triples)==4
            histogram=Counter();seen=set()
            for extra in combinations(sorted(doubles),5):
                select_base={forced,*triples,*extra}
                if len(select_base)!=10 or len({leaf_id(f) for f in select_base})!=10:continue
                for single in by(1)&qotal:
                    pick=select_base|{single}
                    if len({leaf_id(f)for f in pick})!=11:continue
                    if not all(len(pick&occurrences[w])>=4 for w in labels):continue
                    seen.add(tuple(sorted(pick)))
                    stems=max(len(pick&occurrences[w])for w in eligible['L12'])
                    assert stems<4
                    histogram[stems]+=1
            c.update(survivors=len(seen),stem_best_histogram=dict(histogram))
            assert c['survivors']==48
        options.append(c)
    assert sorted(o['capacity_face_relaxed'] for o in options)==[22,23,25]
    return {'eligible':eligible,'branches':options,'twelve_witness_counts':minimums,'constrained_minimum':12}

def main():
    pa=argparse.ArgumentParser();pa.add_argument('project',type=Path)
    a=pa.parse_args();project=a.project;orig=project/'round50-andreeva'
    lock=checked(orig/'SHA256SUMS',ORIGINAL_SHA)
    for line in lock.decode().splitlines():
        h,f=line.split(maxsplit=1); checked(orig/f,h)
    source=load(orig/'SOURCES.json')
    chart=load(orig/'chart.json'); pool=set(json.loads(checked(project/'round19-linear-leaf/images.json',REGISTER_SHA)))
    data={ed:split_records(checked(project/f,source['R:'+f]['sha256']))for ed,f in EDITIONS.items()}
    inc,order,body,hard=complete_counts(data,pool,chart,orig)
    verified_witnesses={}
    for scope, ww in load(orig/'witnesses.json').items():
        verified_witnesses[scope]={}
        for nr,proof in ww.items():
            k=int(nr)
            ff=set(proof['pages'])
            n=Counter(c for f in ff for c in {class_id(x,k)for x in inc[scope][f]})
            supports=sorted(c for c,v in n.items() if v>=4)
            assert len(ff)==proof['witness_size'] and supports==proof['eligible']
            verified_witnesses[scope][nr]=len(ff)
    stats={}
    for k,pages in order.items():
        stats[k]={s:sum(s in got for got in pages.values())for s in derive_targets(chart)}
    result={
        'scope_rows':{ed:{'all':sum(map(len,rows.values())),'HerbP':sum(map(len,body[ed].values())),
                         'HerbP_kinds':dict(Counter(role for rr in body[ed].values()for _,role,_ in rr))}
                      for ed,rows in data.items()},
        'sequence_counts':stats,
        'exact_p672_paths_by_edition':{ed:[p for p,names in order[f'HerbP-whole-{ed}'].items() if 'narrow-p672'in names]for ed in EDITIONS},
        'f9v_by_sequence':{k:rr['f9v']for k,rr in order.items()if k.startswith('HerbP-')},
        'witnesses_verified':len([1 for d in verified_witnesses.values()for _ in d]),
        'HerbP_literal_upper_witness_sizes':{k:v for k,v in verified_witnesses.items()if k.startswith('HerbP-whole-')},
        'hard_diagnostic':stress(chart,hard,orig)
    }
    print(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main()

#!/usr/bin/env python3
"""Independent non-negative integer enumeration. No author code required."""
import json, sys, re
from collections import Counter
from hashlib import sha256
from pathlib import Path

hashes = {"bbfjb":"f9ef5c8e0abb1607751f449cdf3e517c7bbedaa471560e3819dcd6b8ff2e3b9b",
"bbfjj":"df45cfa95fb196861fc7ff8d5d1107fd63df21197de96afb8ba7a20476b9a736",
"bbfbj":"89f37ddd9564c79fb1e4394c927236e20acf31113153d512b7b2e0d218c7c1d4",
"settings":"418915278351ecef3e3fcf52d5a89b00021423edbd7e310388ededece9ee8f76"}
base=Path(sys.argv[1])

def load(name, path):
    data=(base/path).read_bytes()
    assert sha256(data).hexdigest()==hashes[name], (name,path)
    return json.loads(data)

c=load('settings','checksum-settings.json')
eligible=re.compile(c['eligibility']).fullmatch

def solve(rows,must):
    lex=sorted(set(t for row in rows.values() for t in row if eligible(t)))
    ids={w:i for i,w in enumerate(lex)}
    v={}
    left_all=Counter(); right_all=Counter()
    dimensions=['tokens',*range(4),*[('L',w) for w in c['left']],*[('R',w) for w in c['right']]]
    target=(c['token_n'],*c['pos'],*c['left'].values(),*c['right'].values())
    per={w:[0]*len(target) for w in lex}
    per_l={w:Counter() for w in lex}; per_r={w:Counter() for w in lex}
    rmask=[]; fmask={}; ng=[Counter(),Counter()]
    for loc,row in rows.items():
        isq=[w in ids for w in row]
        vals=[1<<ids[w] if a else 0 for a,w in zip(isq,row)]
        if any(isq):
            m=0
            for b in vals: m |= b
            rmask.append(m); face=loc.split('.')[0]; fmask[face]=fmask.get(face,0)|m
        for i,w in enumerate(row):
            if not isq[i]:continue
            per[w][0]+=1
            p=3 if len(row)==1 else 0 if i==0 else 2 if i==len(row)-1 else 1
            per[w][p+1]+=1
            if i:
                a=row[i-1]; per_l[w][a]+=1; left_all[a]+=1
            if i+1<len(row):
                b=row[i+1]; per_r[w][b]+=1; right_all[b]+=1
        for e,n in enumerate((2,3)):
            for i in range(len(row)-n+1):
                if all(vals[i:i+n]):
                    m=0
                    for x in vals[i:i+n]:m|=x
                    ng[e][m]+=1
    for w,x in per.items():
        x[5:]=[per_l[w][k] for k in c['left']]+[per_r[w][k] for k in c['right']]
    need=tuple(sum(v)-t for v,t in zip(zip(*per.values()),target))
    matchings=[]
    possible=[w for w in lex if w not in c['known'] and all(a<=b for a,b in zip(per[w],need))]
    if not(set(must)<=set(possible)):
        return {'types':len(lex),'solutions':0,'reason':'required excluded word violates an upper bound'}
    selected=(c['type_n']-len(lex))*-1
    dimN=len(need)
    seq=sorted((w for w in possible if w not in must),key=lambda w:(-per[w][0],w))
    vectors=[per[w] for w in seq]
    source_full=[1<<ids[w] for w in seq]
    drop_candidates=sum(1<<ids[w] for w in possible)
    rdrop=Counter(x for x in rmask if x & ~drop_candidates==0)
    fdrop=Counter(x for x in fmask.values() if x & ~drop_candidates==0)
    lost_r=len(rmask)-c['loci']; lost_f=len(fmask)-c['faces']
    lost_par=tuple(sum(n.values())-c[f'self_{j}'] for n,j in zip(ng,(2,3)))
    allow=(1<<len(seq))-1
    supp=[sum((1<<i) for i,v in enumerate(vectors) if v[j]) for j in range(dimN)]
    cov=[sorted(range(len(seq)),key=lambda i:vectors[i][j],reverse=True) for j in range(dimN)]
    start_need=tuple(t-sum(per[w][d] for w in must) for d,t in enumerate(need))
    start_mask=sum(1<<ids[w] for w in must)
    count=Counter()

    def check(banned):
        if sum(n for x,n in rdrop.items() if x & ~banned==0)!=lost_r: return False
        if sum(n for x,n in fdrop.items() if x & ~banned==0)!=lost_f: return False
        return all(sum(ct for x,ct in n.items() if x&banned)==l for n,l in zip(ng,lost_par))

    def _internal(i,mask,k,res,banned,word_ids):
        sub=tuple(a-b for a,b in zip(res,vectors[i]))
        if min(sub)<0:return
        rec(mask,k-1,sub,banned|source_full[i],word_ids+(i,))

    def rec(mask,k,res,banned,word_ids):
        if k==0:
            if any(res):return
            count['linear_ok']+=1
            if check(banned):
                matchings.append(sorted([*must,*(seq[i] for i in word_ids)]))
            return
        if res[0]<k:return
        # Eliminate anything exceeding a residual quota; cover positive quota by at least
        # one remaining type, with the next branch by the least inhabited such dimension.
        for j,t in enumerate(res):
            if not t:mask &= ~supp[j]
        if mask.bit_count()<k:return
        focus=None; n_focus=mask.bit_count()+1
        for j,t in enumerate(res):
            if not t:continue
            avail=mask&supp[j]
            if not avail:return
            n=avail.bit_count()
            remaining=t; seen=0
            for i in cov[j]:
                if (avail>>i)&1:
                    remaining-=vectors[i][j]; seen+=1
                    if remaining<=0:break
                    if seen==k: return
            if remaining>0:return
            if n<n_focus:
                focus=avail;n_focus=n
        assert focus is not None
        while focus:
            bit=focus&-focus; focus^=bit
            mask^=bit # All prior alternatives absent; chosen bit not available again.
            _internal(bit.bit_length()-1,mask,k,res,banned,word_ids)

    rec(allow,selected-len(must),start_need,start_mask,())
    matchings.sort()
    assert len(set(tuple(xs) for xs in matchings))==len(matchings)
    above=[]
    for items in matchings:
        left=left_all.copy(); right=right_all.copy()
        for w in items:left.subtract(per_l[w]);right.subtract(per_r[w])
        if (max(v for w,v in left.items() if w not in c['left'])>min(c['left'].values()) or
            max(v for w,v in right.items() if w not in c['right'])>min(c['right'].values())):
            above.append(items)
    return {'types':len(lex),'observed_loci':len(rmask),'observed_faces':len(fmask),
       'eligible_only_after_linear_screen':len(possible),'linear_ok':count['linear_ok'],
       'solutions':len(matchings),'take_prefix_forms':c['type_n'],
       'union_excluded':sorted(set().union(*map(set,matchings))) if matchings else [],
       'necessarily_excluded':sorted(set.intersection(*map(set,matchings))) if matchings else [],
       'solutions_with_an_unlisted_neighbor_exceeding_the_smallest_shown':len(above),
       'sha256_of_json_dumps':sha256(json.dumps(matchings).encode()).hexdigest()}

keys=sys.argv[2:] or ['bbfjb','bbfjj','bbfbj']
for name in keys:
    w=load(name,name+'.json'); forced=solve(w,tuple(c['excluded'])); free=solve(w,())
    print(name,json.dumps({'conditioned_excluded':forced,'no_required_exclusion':free},sort_keys=True),flush=True)

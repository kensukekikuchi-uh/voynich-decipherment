#!/usr/bin/env python3
"""Read-only supplemental audit. The independent checks below do not import experiment code."""
import argparse
from collections import Counter
import csv
from decimal import Decimal as D, localcontext
from hashlib import sha256
from itertools import product, permutations
import json
from math import acos, asin, cos, degrees, radians, factorial, prod
from pathlib import Path
import re

BASE={
 'round29-preedy': ('38328b5835c4d6fe9e6110a0a3ee2874a8b09c27fb9c826331f4c694356b2d31',18),
 'round26-skenandore': ('4c66f8625df69bd6eb18e00f7668e372d90708601e199e30c53871555557b878',17),
 'round25-andalo': ('476f0f48efd37d00239b70fac8e23dc7b38cca853550a22a3bcd345a131956bb',10),
 'round27-du-bruyn': ('2ee67cf60267dee9d3a20455a7ce5653fc0d4347e6c47bbcf324ae4d6cc9421a',12),
}
TX={
 'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
}
def digest(p):return sha256(p.read_bytes()).hexdigest()
def baseline(root):
    r={}
    for k,(h,n) in BASE.items():
        p=root/k;lst=p/'SHA256SUMS'
        assert digest(lst)==h,k
        lines=lst.read_text().splitlines()
        assert len(lines)==n,k
        for line in lines:
            v,name=re.fullmatch(r'([a-f0-9]{64}) [ *](.+)',line).groups()
            f=Path(name)
            assert not f.is_absolute() and '..' not in f.parts and digest(p/f)==v,(k,name)
        r[k]=dict(manifest_sha256=h,listed_files_verified=n)
    return r

def mins(s):
    h,m=map(int,s.split(':'))
    return h*60+m

def clock(s):return tuple(map(mins,s.split('-')))

def readcsv(d,name):
    with (d/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.reader(f))

def preedy(d):
    min_nominal=90-5-1.25
    min_wide=90-31.25-degrees(acos(cos(radians(10))**2))
    physical_upper=degrees(asin(.47/.98))
    assert min_wide>physical_upper
    caps=dict(min_nominal_deg=min_nominal,min_wide_deg=min_wide,mercury_upper_deg=physical_upper)
    y=readcsv(d,'21r-E1401.csv')[4:]
    solar=[clock(r[1]) for r in y];v=[clock(r[11]) for r in y]
    all_dates=[r[0] for r in y]; 
    source=readcsv(d,'21r-windows.csv')[12:]
    windows=[(all_dates.index(r[4]),all_dates.index(r[5])) for r in source if r[4] in all_dates]
    a=min(s for s,_ in windows);b=max(t for _,t in windows)
    assert all(r<s for r,s in v[a-1:b+1])
    dawn=[v[i][0]-solar[i][0] for i in range(a,b+1)]
    prev=[1440-v[i-1][1] for i in range(a,b+1)]
    assert len(dawn)==len(prev)==216
    assert (len(windows),min(dawn),min(prev),sum(min(r,s)<=30 for r,s in zip(dawn,prev)))==(56,48,77,0)
    day=all_dates.index('26 Jan 1401')
    assert (solar[day][0],v[day][0])==(435,485)
    ee=readcsv(d,'21r-E1399.csv')[4:]; pp=readcsv(d,'21r-P1399.csv')[7:]
    assert len(ee)==len(pp)==365
    assert all(rr[0]==ss[1] for rr,ss in zip(ee,pp))
    eq={planet:sum(r[idx]==s[33] for r,s in zip(ee,pp)) for planet,idx in [('Mercury',8),('Mars',14)]}
    assert eq==dict(Mercury=0,Mars=365)
    return dict(geometry=caps,n_windows=len(windows),first=all_dates[a],last=all_dates[b],
        union_envelope_days=b-a+1,shortest_late_rise_min=min(dawn),
        shortest_prev_set_lead_min=min(prev),dawn_days_passing=0,jan26_sunrise_min=435,
        jan26_venus_rise_min=485,AH_1399_exact_days=eq)

SIGNS=('f72v3','f73v','f72r3','f70v2','f72r2','f72v1')
PAIR={
'fire': ('f72v3','f73v',17,{10},16,set(),[10]),
'water': ('f72r3','f70v2',17,set(),17,set(),[]),
'air': ('f72r2','f72v1',16,set(),17,{3},[3]),
}
def segments(txt,undecided_ligatures):
    txt=txt.replace('<->',',')
    txt=re.sub(r'<![^>]*>','',txt)
    txt=re.sub(r'@\d+;','?',txt)
    if undecided_ligatures:
        txt=re.sub(r'\{[^}]*\}','?',txt)
    else:
        txt=txt.replace('{','').replace('}','')
    pieces=[x.split(':') if i%2 else (x,) for i,x in enumerate(re.split(r'\[([^\[\]]+)\]',txt))]
    for alt in product(*pieces):
        parts=''.join(alt).split(',')
        for opts in product(('','.'),repeat=len(parts)-1):
            raw=parts[0]+''.join(a+b for a,b in zip(opts,parts[1:]))
            yield tuple(w if re.fullmatch('[a-z]+',w) else '?' for w in raw.split('.') if w)

def andalo_data(p,unc):
    assert digest(p)==TX[p.name]
    rings={s:[] for s in SIGNS}
    for l in p.read_text(encoding='latin1').splitlines():
        m=re.fullmatch(r'<(f\w+)\.\d+,@Cc>\s*(.*)',l)
        if m and m[1] in rings:
            rings[m[1]].append(set(segments(m[2].strip(),unc)))
    assert sorted(map(len,rings.values()))==[3,3,3,3,3,4]
    return rings

def cycle_n(panel,n):
    return { z[i:i+n] for ring in panel for seq in ring if n<=len(seq)
               for z in [seq+seq] for i in range(len(seq)) }

def compatible(x,y):
    if x&y:return True
    for v,w in ((x,y),(y,x)):
        for a in v:
            if '?' not in a:continue
            if any(all(c==d or c=='?' or d=='?' for c,d in zip(a,b))for b in w):
                return True
    return False

def cut_patterns(panel,n,omit):
    lengths=[{len(x) for x in r}for r in panel]
    seen=set()
    for count in range(1,len(lengths)+1):
        for order in permutations(range(len(lengths)),count):
            for vals in product(*(lengths[q] for q in order)):
                if count==1:
                    if n<=vals[0]:seen.add(())
                    continue
                for piece_a in range(1,min(vals[0],n)+1):
                    middle=vals[1:-1]
                    end=n-piece_a-sum(middle)
                    if 0<end<=vals[-1]:
                        t=0;cuts=[]
                        for size in (piece_a,*middle):
                            t+=size;cuts.append(t-sum(i<t for i in omit))
                        seen.add(tuple(cuts))
    return seen

def required(panel1,panel2,n1,o1,n2,o2,blocks):
    N=n1-len(o1)
    assert N==n2-len(o2)
    best=N
    for a,b in product(cut_patterns(panel1,n1,o1),cut_patterns(panel2,n2,o2)):
        positions=sorted(set((0,N,*a,*b,*blocks)))
        sizes=[b-a for a,b in zip(positions,positions[1:])]
        best=min(best,max(sizes))
    return best

def andalo(d):
    out={}
    for p in (d/'ZL3b-n.txt',d/'IT2a-n.txt'):
        for u in (False,True):
            result={}
            data=andalo_data(p,u)
            for typ,(f,g,n1,o1,n2,o2,cuts) in PAIR.items():
                r=required(data[f],data[g],n1,o1,n2,o2,cuts)
                i=1
                while compatible(cycle_n(data[f],i),cycle_n(data[g],i)):i+=1
                result[typ]=dict(necessary_contiguous=r,longest_contiguous_generous=i-1,verdict='insufficient' if i-1<r else 'not_decided')
            out.setdefault(p.name,{})['ligature_words_as_unknown' if u else 'EVA_components']=result
    return out

def rejected_order_counts(masks):
    # Independent forward count of all category-sequence prefixes that have not
    # reached the success state. Remove the successful paths; subtract final
    # failures from the multinomial denominator. The empty category is ignored.
    ks=tuple(sorted(k for k in masks if k))
    counts=tuple(masks[k] for k in ks)
    path='TPRAM'
    active={(counts,0):1}
    for _ in range(sum(counts)):
        next_states=Counter()
        for (remaining,step),ways in active.items():
            for i,n in enumerate(remaining):
                if not n:continue
                j=step+int(path[step] in ks[i])
                if j==len(path):continue
                tail=(*remaining[:i],n-1,*remaining[i+1:])
                next_states[tail,j]+=ways
        active=next_states
    total=factorial(sum(counts))//prod(factorial(n) for n in counts)
    fail=sum(active.values())
    return total-fail,total

def captured(root):
    s=json.loads((root/'round26-skenandore/orders.json').read_text())
    rec={}
    for ed,m in s.items():
        a,b=rejected_order_counts(m['masks'])
        assert (a,b)==(m['complete_orders'],m['possible_orders'])
        rec[ed]=dict(success=a,total=b,failed=b-a)
    d=json.loads((root/'round27-du-bruyn/weights.json').read_text())
    scores=[D(v)for k,v in d['reported_table']]
    with localcontext() as c:
        c.prec=50
        tol=D('.0005')
        lower=[x-tol for x in scores]
        max_l1=max(D(7).ln()/(D(b).ln() if b else 1)for b in (None,2,10))
        assert sum(lower)>max_l1 and sum(x*x for x in lower)>1
        counts={}
        for b in (None,2,10):
            f=(D(b).ln() if b else 1)
            vals=[(D(7)/D(j)).ln()/f for j in range(1,7)]
            bound=int((max(scores)+tol)/min(vals))+1
            assert bound*min(vals)>max(scores)+tol
            candidates=[n*w for n in range(1,bound+1) for w in vals]
            counts[b or 'e']=sum(any(abs(v-x)<=tol for v in candidates)for x in scores)
        assert sum(counts.values())==0
    return dict(Skenandore_orders=rec, Du_Bruyn=dict(raw_reproduced_by_log_base=counts, L1_min=str(sum(lower)), L2_sq_min=str(sum(x*x for x in lower))))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--experiments',type=Path,required=True)
    ap.add_argument('--preedy-input',type=Path)
    ap.add_argument('--andalo-transcriptions',type=Path)
    a=ap.parse_args();out={'baselines':baseline(a.experiments), 'extra_summary':captured(a.experiments)}
    if a.preedy_input:out['Preedy_independent']=preedy(a.preedy_input)
    if a.andalo_transcriptions:out['Andalo_independent']=andalo(a.andalo_transcriptions)
    print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=False))
if __name__=='__main__':main()

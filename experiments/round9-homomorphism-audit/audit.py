#!/usr/bin/env python3
"""Independent exact necessary-condition replay: no Voynich input or results."""
import argparse
from collections import Counter
from functools import cache
from itertools import product
from pathlib import Path
import json
import random

ROOT = Path(__file__).resolve().parent
ABC = ':RZ^LI8wptMH@6chQo34F5BK&Ju2g*dTDb=x+mY197/'
KEY = ['', 'n','r','','a','l','u','d','','','t','m','u','a','q','','','o','','i','o','s','u','b','con','et','quo','','e','g','e','','i','papa','','s','i','e','','','a','p','c','']
assert len(ABC)==43 and len(KEY)==44
QRS = (1,2,3,4,5,8,16,32,64,128,256,512,1024,2048,4096,8192)


def words(maxlen, alphabet='ab'):
    return [''.join(t) for n in range(maxlen+1) for t in product(alphabet, repeat=n)]


@cache
def z_greedy(s):
    n,j,count=len(s),0,0
    while j<n:
        lower, upper = 1, min(j,n-j)
        step=1
        while lower<=upper:
            m=(lower+upper)//2
            if s.find(s[j:j+m],0,j)!=-1:
                step=m
                lower=m+1
            else:
                upper=m-1
        count+=1
        j+=step
    return count


def z_min_nonoverlap(s):
    n=len(s)
    dist=[n+1]*(n+1)
    dist[0]=0
    for j in range(n):
        dist[j+1]=min(dist[j+1],dist[j]+1)
        for start in range(j):
            for k in range(1,min(j-start,n-j)+1):
                if s[start+k-1]!=s[j+k-1]:
                    break
                dist[j+k]=min(dist[j+k],dist[j]+1)
    return dist[-1]


def grams(s,k):
    return Counter(s[j:j+k] for j in range(max(0,len(s)-k+1)))


def partition(C,w,o,U):
    return Counter(C[i:i+w] for i in range(o,len(C)-w+1,w) if not any(c in U for c in C[i:i+w]))


def source_stats(C,kmax,wmax,U):
    fact_pos={}
    for k in range(1,kmax+1):
        for j in range(len(C)-k+1):
            fact_pos.setdefault(C[j:j+k],[]).append(j)
    repeated = {s:pos for s,pos in fact_pos.items() if len(pos)>1}
    tiles = {(w,o):partition(C,w,o,U) for w in range(1,wmax+1) for o in range(w)}
    return repeated, tiles


def available_counts(t,kmax):
    return [list(grams(t,k).values()) for k in range(1,kmax+1)]


def qf(value,r):
    return value//r


def qh(value,r):
    return max(0,value-r)


def morphology_checks(C,h,U='',t=None,kmax=4,wmax=3,rs=(1,2,3),stats=None,assert_positions=False):
    assert set(U).issubset(C) and all(C.count(u)==1 and len(h[u])<=4 for u in U)
    H=''.join(h[c] for c in C)
    T=H if t is None else t
    assert H in T
    E=sum(max(0,len(h[g])-1) for g in set(C)-set(U))
    budgets = []
    for rev in (False,True):
        pc = C[::-1] if rev else C
        ph = H[::-1] if rev else H
        images = [x[::-1] if rev else x for x in (h[g] for g in set(C))]
        # "middle" counts private singletons as part of the total alphabet.
        middle=z_greedy(pc)-len(set(C))+sum(map(z_greedy,images))
        upper=z_greedy(pc)+E+3*len(U)
        assert z_greedy(ph)<=middle<=upper,('LZ',C,h,U,rev)
        budgets.append((z_greedy(pc),z_greedy(ph),middle,upper))
    repeated,tiles=stats or source_stats(C,kmax,wmax,U)
    output=available_counts(T,kmax)
    maxima=[max(q,default=0) for q in output]
    ln={s:sum(len(h[c]) for c in s) for s in repeated}
    if assert_positions:
        P=[0]
        for g in C:
            P.append(P[-1]+len(h[g]))
        for s,positions in repeated.items():
            if ln[s]:
                q={P[i] for i in positions}
                assert len(q)==len(positions),('Starts coalesced',C,h,s,positions)
                assert len({H[P[i]:P[i]+ln[s]] for i in positions})==1
    for s,pos in repeated.items():
        for k,cap in enumerate(maxima,1):
            assert len(pos)<=cap or ln[s]<k,('Factor',C,h,s,len(pos),k,cap)
    for k,vals in enumerate(output,1):
        for r in rs:
            for q in (qf,qh):
                cap=sum(q(cnt,r) for cnt in vals)
                for (w,o), ts in tiles.items():
                    need=sum(q(freq,r)*max(0,sum(len(h[g]) for g in s)-k+1) for s,freq in ts.items())
                    assert need<=cap,('Packing',C,h,k,r,q.__name__,w,o,need,cap)
    return H,E,budgets


def minimality_control(m):
    c=words(m)
    for s in c:
        assert z_greedy(s)==z_min_nonoverlap(s),('Greedy minimality',s)
    return len(c)


def mosaic_controls(max_c=6,max_image=3,unknown_limit=6):
    count=0
    largest_lengths=[0,0]
    maps=words(max_image)
    for C in words(max_c):
        st=source_stats(C,4,3,'')
        from_cache = set()
        for a,b in product(maps,repeat=2):
            # Count atlas hypotheses across both alphabet entries even if one is unused;
            # avoid recomputing when the used restriction is identical.
            hd={'a':a,'b':b}
            canon=tuple(hd[x] for x in sorted(set(C)))
            if canon in from_cache:
                continue
            from_cache.add(canon)
            H,E,_=morphology_checks(C,hd,stats=st,assert_positions=True)
            largest_lengths[0]=max(largest_lengths[0],len(H))
            largest_lengths[1]=max(largest_lengths[1],E)
            count+=1
    # Leading/trailing/adjacent/inside unknown positions; model may erase each independently.
    rng=random.Random(904729)
    unknown_count=0
    image4=words(4)
    for n in range(1,unknown_limit+1):
        for i, seq in enumerate(product('ab?',repeat=n)):
            unknown_slots=[t for t in range(n) if seq[t]=='?']
            if not unknown_slots:
                continue
            C=''.join(chr(0xe000+t) if c=='?' else c for t,c in enumerate(seq))
            units=''.join(C[t] for t in unknown_slots)
            st=source_stats(C,4,3,units)
            for _ in range(3):
                h={'a':rng.choice(maps),'b':rng.choice(maps)}
                h.update({u:rng.choice(image4) for u in units})
                T='abba'+''.join(h[c] for c in C)+'aab'
                morphology_checks(C,h,U=units,t=T,stats=st,assert_positions=True)
                unknown_count+=1
    assert unknown_count
    return {'known_pairs_unique_on_used_alphabet':count,'private_unknown_assignments':unknown_count,
            'max_decoded_length':largest_lengths[0],'max_known_macro_excess_tested':largest_lengths[1]}


def historical(root):
    out={}
    for label in ['PASINI','R1','R2']:
        x=(root/(label+'.txt')).read_text(encoding='ascii').strip()
        vals=list(''.join(x.split())) if label=='PASINI' else x.split()
        if label=='PASINI':
            ids=[ABC.index(c)+1 if c!='?' else None for c in vals]
        else:
            ids=[int(c) if c!='?' else None for c in vals]
        C=''.join(chr(0x410+i) if i is not None else chr(0xe000+j) for j,i in enumerate(ids))
        U=''.join(C[j] for j,i in enumerate(ids) if i is None)
        h={C[j]:KEY[i] if i is not None else '?' for j,i in enumerate(ids)}
        outtext,E,budgets=morphology_checks(C,h,U,kmax=12,wmax=6,rs=QRS,assert_positions=True)
        n=len(outtext)
        q=Counter(h[g] for g in set(C)-set(U))
        out[label]={'source_symbols':len(C),'known_used_alphabet':len(set(C)-set(U)),
                   'private_unknowns':len(U),'literal_unknown_marker_width':1,
                   'target_letters':n,'translation_budget':E,
                   'known_null_symbols':q[''],'known_multi_length_symbols':sum(cnt for s,cnt in q.items() if len(s)>1),
                   'known_homophonic_classes':sum(cnt>1 for s,cnt in q.items() if s),
                   'LZ_fwd':[int(v) for v in budgets[0]],'LZ_rev':[int(v) for v in budgets[1]]}
    return out


def boundaries():
    # All small target lengths, inclusive bin starts and exclusive covers.
    cnt=0
    for n in range(0,9):
        for M in range(0,n+1):
            for a in range(n+1):
                for b in range(a,n+1):
                    for j in range(a,b+1):
                        for l in range(min(M,n-j)+1):
                            assert a<=j and j+l<=min(n,b+M)
                            cnt+=1
    return cnt


def certificates():
    # Independently test coefficient-residual arithmetic on simple exact integer examples,
    # never infer whether any actual solver generated a claimed certificate.
    n=0
    rng=random.Random(319)
    for _ in range(99):
        caps=[rng.randint(0,9) for i in range(3)]
        nrows=4
        xseed=[rng.randint(0,k) for k in caps]
        A=[[rng.randint(-4,4) for k in caps] for j in range(nrows)]
        b=[sum(a*v for a,v in zip(row,xseed))+rng.randint(0,5) for row in A]
        weights=[rng.randint(0,6) for _ in range(nrows)]
        D=rng.randint(1,5)
        c=[rng.randint(-2,5) for _ in caps]
        S=[sum(weights[i]*A[i][j] for i in range(nrows)) for j in range(len(caps))]
        R=[max(0,D*target-got) for target,got in zip(c,S)]
        upper=sum(w*v for w,v in zip(weights,b))+sum(r*k for r,k in zip(R,caps))
        for tup in product(*(range(k+1) for k in caps)):
            if all(sum(a*v for a,v in zip(row,tup))<=v for row,v in zip(A,b)):
                n+=1
                assert D*sum(a*v for a,v in zip(c,tup))<=upper
    return n


def negative_controls():
    # Exceeding target count can be unsound if a printed question mark denotes independently uncertain units.
    wrong_C='??'; corrected_C='\ue001\ue002'; T='ab'
    wrong_count=grams(wrong_C,1)['?']
    assert wrong_count>max(grams(T,1).values())
    morphology_checks(corrected_C,{'\ue001':'a','\ue002':'b'},U=corrected_C,t=T)
    # Uniform q, but overlapping starts cannot be counted twice in a claimed disjoint partition.
    C='aaaa'; T='aaaa'; w=2; k=2
    n_overlap=sum(qf(v,2) for v in grams(C,w).values())
    assert n_overlap==1  # one class, this particular quotient alone does not falsify
    full_tile_width=3
    wrong_need=sum(v*(len(s)-1+1) for s,v in grams(C,full_tile_width).items())
    true_cap=sum(grams(T,1).values())
    assert wrong_need==6 and true_cap==4
    # Coalescence across different source factors; summing raw multiplicities then testing
    # one target kgram needs a disjoint tiled-offset account.
    C='baaa'; hd={'a':'a','b':''}; H='aaa'
    prefixes=[sum(len(hd[x]) for x in C[:i]) for i in range(len(C))]
    assert prefixes[0]==prefixes[1] and H.startswith('a')
    # If a comparison is merely a supersequence, not a contiguous cover, it can lose a target kgram.
    assert 'aa' not in 'aba' and 'a' in 'aba'
    # If q is nondecreasing but not superadditive, independent groups can overflow its cap
    # when their kgrams collide into the same target value.
    # C='ab'; disjoint width 1; both emit 'x'; q=count_nonzero, left=2, right=1.
    assert sum(min(1,x) for x in grams('ab',1).values())==2
    assert sum(min(1,x) for x in grams('xx',1).values())==1
    # z is not necessarily monotone when letters prepend. This matters if somebody
    # binary searches the *reversed* slice while lengthening its original right endpoint.
    # Suffix tests anchored at the right *can* use monotonicity under appending in reverse.
    pre = []
    for s in words(9):
        pre=[(s,c,z_greedy(s),z_greedy(c+s)) for c in 'ab' if z_greedy(s)>z_greedy(c+s)]
        if pre:
            break
    assert pre
    # These necessary budgets do not check positions even with fixed lengths.
    C,T='aab','aba'
    qa,ta=source_stats(C,4,3,'')
    assert z_greedy(T)<=z_greedy(C) and z_greedy(T[::-1])<=z_greedy(C[::-1])
    assert all(all(len(pos)<=max(grams(T,k).values(),default=0) or len(s)<k for k in range(1,5)) for s,pos in qa.items())
    assert all(all(
        sum(q(f,r)*max(0,len(s)-k+1) for s,f in ts.items()) <=
        sum(q(f,r) for f in grams(T,k).values()) for ts in ta.values())
        for k in range(1,5) for r in (1,2,3,4) for q in (qf,qh))
    assert T[0]!=T[1]
    # Stronger counterexample, independent of any chosen fixed length vector:
    # the test permits len(h(a))=len(h(b))=1, but no length vector is an actual solution.
    CC, TT = 'aaabbb','aabbab'
    aa,bb=source_stats(CC,12,6,'')
    assert z_greedy(TT)<=z_greedy(CC) and z_greedy(TT[::-1])<=z_greedy(CC[::-1])
    for k in range(1,13):
        cap=grams(TT,k)
        assert all(len(pos)<=max(cap.values(),default=0) or len(s)<k for s,pos in aa.items())
        for r in QRS:
            for q in (qf,qh):
                assert all(sum(q(f,r)*max(0,len(s)-k+1) for s,f in ts.items()) <=
                           sum(q(f,r) for f in cap.values()) for ts in bb.values())
    # n=6=3 la+3 lb; the three possibilities for la+lb=2 exhaust
    # all fixed maps with insertions, erasures and symbol collisions allowed.
    assert all(TT[:la]*3+TT[3*la:3*la+lb]*3!=TT for la,lb in [(0,2),(1,1),(2,0)])
    return {'overlap_example_wrong_need':wrong_need,'overlap_true_capacity':true_cap,
            'prefix_growth_nonmonotone':pre[0],
            'fixed_lengths_pass_relaxation_with_inconsistent_positions':{'cipher':C,'candidate':T,'lengths':{'a':1,'b':1}},
            'all_relaxations_pass_but_no_fixed_h':{'cipher':CC,'candidate':TT,'passing_lengths':{'a':1,'b':1}}}


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--historical',type=Path,default=ROOT.parent/'round5-steno')
    p.add_argument('--max-c',type=int,default=6)
    p.add_argument('--out',type=Path,default=ROOT/'result.json')
    a=p.parse_args()
    result={
        'greedy_vs_independent_optimal_dp':minimality_control(10),
        'small_morphisms':mosaic_controls(a.max_c),
        'contiguous_half_open_bin_cases':boundaries(),
        'algebraic_certificate_cases':certificates(),
        'outside_scope_counterexamples':negative_controls(),
        'historical_chart_controls':historical(a.historical)}
    a.out.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()

#!/usr/bin/env python3
import argparse, itertools, random, math, subprocess, tempfile
from pathlib import Path
ap=argparse.ArgumentParser()
ap.add_argument('executable',type=Path)
ap.add_argument('tables',type=Path)
ap.add_argument('--toy-only',action='store_true')
a=ap.parse_args()
b=a.executable.resolve()
def run(fn,ps,thr):
    q=subprocess.run([str(b),str(fn),str(ps),str(thr)],capture_output=True,check=True,text=True)
    raw=[tuple(map(int,l.split()))for l in q.stdout.splitlines()]
    return raw,q.stderr.strip()
def weighted(raw):
    belowUnion=belowLegal=met=0
    for d,n,u,g,w in raw:
        assert d==raw[d][0] and min(n,u,g,w)>=0
        done=u+g+w;assert done<=n
        if d:assert raw[d-1][1]==(n-done)*d
        else:assert n==done
        f=math.factorial(d);belowUnion+=u*f;belowLegal+=g*f;met+=w*f
    assert raw[-1][1]==1 and belowUnion+belowLegal+met==math.factorial(len(raw)-1)
    return belowUnion,belowLegal,met
rng=random.Random(20261216083217)
n_trials=0
with tempfile.TemporaryDirectory()as td:
    d=Path(td);f=d/'input.txt';p=d/'parses.txt'
    for M in range(2,7):
        for test in range(8):
            N=rng.randrange(4,15);K=rng.randrange(3,8)
            groups=[]
            for i in range(K):
                pool=rng.sample(range(N),rng.randrange(1,N+1))
                # Physical windows normally belong to only one row; enforce that below with fixed slabs.
                groups.append(pool)
            groups=[list(range(i,N,K))for i in range(K)]
            options=[]
            for eligible in groups:
                options.append([tuple(sorted(rng.sample(eligible,rng.randrange(len(eligible)+1))))for _ in range(rng.randrange(1,5))])
            assert len(options)==K
            with p.open('w')as g:
                print(K,file=g)
                for o in options:
                    print(len(o),file=g)
                    for seq in o:print(len(seq),*seq,file=g)
            cand=[]
            with f.open('w')as g:
                print(N,M,file=g)
                for j in range(N):
                    dom=rng.sample(range(1,M+1),rng.randrange(1,M+1));dom.sort()
                    pairs=sorted({tuple(rng.sample(range(1,M+1),len(dom)))for _ in range(rng.randrange(0,6))})
                    cand.append((dom,set(pairs)))
                    print(j,1,len(dom),len(pairs),*dom,file=g)
                    for z in pairs:print(*z,file=g)
            exact=[]
            for q0 in itertools.permutations(range(1,M+1)):
                active=[tuple(q0[x-1]for x in u)in v for u,v in cand]
                exact.append(sum(max(sum(active[j]for j in seq)for seq in o) for o in options))
            th=max(exact)
            for threshold in sorted({th//2,th,th+1}):
                r,_=run(f,p,threshold);w=weighted(r)
                assert w[-1]==sum(val>=threshold for val in exact)
                n_trials+=1
print(f'Small exhaustive certificate tests: {n_trials}, 2–6 freely relabelled signs.')
if not a.toy_only:
    where=a.tables
    out=[]
    for tag,thr in [('ZL-mi-R',22),('RF-mii-F',19),('ZL-gii-R',19)]:
        raw,detail=run(where/(tag+'.numeric-input'),where/(tag+'.row-parses'),thr)
        u,g,w=weighted(raw);assert len(raw)==23 and w==0
        with (where/(tag+'-branch.tsv')).open('w') as file:
            print('free\tnodes\tpruned_union\tpruned_legal\tterminal_meets_goal',file=file)
            for z in raw:print(*z,sep='\t',file=file)
        out.append((tag,thr,sum(z[1]for z in raw),u,g,w,detail))
        print(*out[-1],sep='\t',flush=True)
    with (where/'independent-proof.tsv').open('w')as f:
        print('setting\tgoal\tnodes\tpermutations_pruned_by_union\tpermutations_pruned_by_legal_bound\tgoal_reachable_permutations\tcontext',file=f)
        for r in out:print(*r,sep='\t',file=f)

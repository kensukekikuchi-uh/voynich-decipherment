#!/usr/bin/env python3
"""Exact word-retention and inversion tests for the *strict* alphagram model.
This is stronger than and distinct from arbitrary within-word permutation.
Requires Python 3.10+, NumPy, SciPy (milp). Uses files fetched by probe.py.
"""
import json,sys,math,random,statistics
from collections import Counter,defaultdict
from itertools import combinations,groupby
import numpy as np
from scipy.optimize import milp,LinearConstraint,Bounds
from scipy.sparse import coo_matrix
import probe as q
import bag_probe as bg
def collapse(w):return ''.join(k for k,g in groupby(w))
def inversion(w):
    return Counter((i,j) for i,j in combinations(w,2) if i!=j)
def clean(ws):return [w for w in ws if '*' not in w and '?' not in w]

def solve(words,kind='whole',timelimit=45):
    letters=sorted(set(''.join(words)))
    p=list(combinations(letters,2))
    data=[];rr=[];cc=[];lo=[];hi=[]
    ix={v:i for i,v in enumerate(p)}
    coeff=[0.]*len(p);offset=0
    def add(items,minval,maxval):
        for i,v in items:
            rr.append(len(lo));cc.append(i);data.append(v)
        lo.append(minval);hi.append(maxval)
    # x_ij=1 iff i precedes j for the implicitly sorted (i,j), i<j.
    # triangle inequalities eliminate all cycles in a tournament.
    for x,y,z in combinations(letters,3):
        add([(ix[x,y],1),(ix[y,z],1),(ix[x,z],-1)],0,1)
    if kind=='inversions':
        c=Counter()
        for w,n in Counter(words).items():
            for ij,v in inversion(w).items():c[ij]+=n*v
        for i,j in p:
            offset+=c[i,j];coeff[ix[i,j]]=c[j,i]-c[i,j]
    elif kind=='whole':
        # y_w=1 iff every successive strict comparison agrees with the order.
        # If x is binary, y in [0,1] is already binary at the optimum.
        for w,n in Counter(map(collapse,words)).items():
            if len(w)<2:offset-=n;continue
            if len(w)!=len(set(w)):continue # an unavoidable a...b...a contradiction
            y=len(coeff);coeff.append(-n)
            for i,j in zip(w,w[1:]):
                if i<j:add([(y,1),(ix[i,j],-1)],-np.inf,0)
                else:add([(y,1),(ix[j,i],1)],-np.inf,1)
    else:raise ValueError(kind)
    m=coo_matrix((data,(rr,cc)),shape=(len(lo),len(coeff))).tocsc()
    opt=milp(np.array(coeff,dtype=float),integrality=np.array([1]*len(p)+[0]*(len(coeff)-len(p))),
        bounds=Bounds(0,1),constraints=LinearConstraint(m,lo,hi),options={'mip_rel_gap':0.0,'time_limit':timelimit})
    if opt.x is None:raise RuntimeError(opt.message)
    pos=Counter({i:0 for i in letters})
    for (i,j),v in zip(p,opt.x):pos[j if v>.5 else i]+=1
    assert sorted(pos.values())==list(range(len(letters)))
    order=''.join(sorted(letters,key=pos.get))
    z=check(words,order)
    if kind=='inversions':assert abs(z['inversions']-(opt.fun+offset))<.001
    if kind=='whole':assert abs(-z['retained']-(opt.fun+offset))<.001
    out=dict(order=order,status=int(opt.status),best_min_bound=opt.mip_dual_bound+offset,primal=opt.fun+offset,
             opt_gap=opt.mip_gap,integer_certified=(math.ceil(opt.mip_dual_bound+offset-1e-6)==round(opt.fun+offset)),scored=z)
    return out

def check(ws,order):
    pos={c:i for i,c in enumerate(order)}
    eligible=[w for w in ws if set(w)<=set(pos)]
    counts=Counter(eligible);c=Counter()
    bad=0;internal=0
    for w,n in counts.items():
        bad+=n*int(any(pos[a]>pos[b] for a,b in zip(w,w[1:])))
        internal+=n*(len(collapse(w))!=len(set(w)))
        for ij,v in inversion(w).items():c[ij]+=n*v
    mx=sum(c.values());e=sum(n for (x,y),n in c.items() if pos[x]>pos[y])
    return dict(n=len(ws),eligible=len(eligible),chars=sum(map(len,eligible)),retained=len(eligible)-bad,
        retained_rate=1-bad/len(eligible),inversions=e,mean_inversions=e/len(eligible),random_expectation=mx/2/len(eligible),
        random_over_observed=mx/2/e if e else None,intrinsic_conflicts=internal,
        irreducible_pairwise_bound=sum(min(c[i,j],c[j,i]) for i,j in combinations(order,2)))
def draw_pseudowords(ws,n,depth,seed):
    rng=random.Random(seed);edges=defaultdict(list)
    for w in ws:
        s='^'*depth+w+'$'
        for j in range(len(w)+1):edges[s[j:j+depth]].append(s[j+depth])
    for _ in range(n):
        key='^'*depth;word=''
        while True:
            v=rng.choice(edges[key])
            if v=='$':break
            word+=v;key=(key+v)[-depth:]
        yield word
def run():
    if '--fetch' in sys.argv:q.fetch()
    a,b=bg.partition(bg.rk());train=clean(bg.words(a));held=clean(bg.words(b))
    r={}
    full=train+held
    for k,ws in [('RK_B',full),('RK_train',train),('CD_all',clean(q.flatten(q.ivt('CD2a-n.txt').values())))]:
        r[k]={}
        for mode in ['inversions','whole']:
            x=solve(ws,mode)
            r[k][mode]=x
            print(k,mode,round(x['best_min_bound'],5),round(x['primal'],5),x['status'],x['scored']['retained'],x['scored']['mean_inversions'],flush=True)
    order=r['RK_train']['whole']['order'];inv=r['RK_train']['inversions']['order']
    def evaluate(x):
        return dict(whole_order=check(x,order),inversion_order=check(x,inv))
    r['RK_heldout']=evaluate(held)
    rr=random.Random(937476)
    r['letter_permutation']=evaluate([''.join(rr.sample(w,len(w))) for w in held])
    r['synthetic']={}
    for depth in [1,2]:
        # Nonsemantic generator learns only transitions inside training words.
        # Same number of draws as heldout tokens; no peeking at heldout lengths.
        x=list(draw_pseudowords(train,len(held)*50,depth,5556+depth))
        vals=[evaluate(x[i:i+len(held)]) for i in range(0,len(x),len(held))]
        summary={}
        for how,f in [('whole_order','retained_rate'),('inversion_order','random_over_observed'),('inversion_order','mean_inversions')]:
            scores=[v[how][f] for v in vals]
            summary[f]=dict(mean=statistics.mean(scores),min=min(scores),max=max(scores))
        r['synthetic'][str(depth)]=dict(draws=50,summary=summary)
    # Positive and reference Hebrew conditions keep the same number of word slots.
    old=q.flatten(q.lexicon()['Gen'])[:len(full)]
    r['reference_heb']=solve(old,'inversions')
    r['positive_sorted']=check([''.join(sorted(w)) for w in old],''.join(sorted(set(''.join(old)))))
    print('synthetic',r['synthetic'],flush=True)
    (q.HERE/'order_results.json').write_text(json.dumps(r,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
if __name__=='__main__':run()

"""Recompute exact inference without pair.hist; brute-force partial permutations.
For calibration, use direct hypergeometric sampling after fixing the selected rows.
If original corpus path supplied, rebuild donor/slot matrices by an independent parser.
"""
from pathlib import Path
from collections import Counter,defaultdict
from math import comb,prod
from fractions import Fraction as F
from itertools import permutations,product
from hashlib import sha256
import json,sys,re
HERE=Path(__file__).resolve().parent
G=json.loads((HERE.parent/'round2-abbreviation/r2_folds.json').read_text())
R=json.loads((HERE/'results.json').read_text())
C=json.loads((HERE/'calibration.json').read_text())
P=json.loads((HERE/'positions.json').read_text())
def norm(g):
    mass=sum(g.values())
    return {int(i):F(v,mass)for i,v in g.items()if v}
def verify_null(r):
    H=Counter({0:F(1)});mean=defaultdict(F);actual=Counter()
    for b in r['strata_nonzero']:
        p=b['block'][0];g=G[p]['bifolium'];A=b['allowed_columns_zero_based'];n=b['n']
        I=[i for i,y in enumerate(A)if y]
        assert len(I)<=3
        tall=Counter(sum(j in A[i]for i,j in zip(I,L))for L in permutations(range(n),len(I)))
        z=norm(tall)
        assert z==norm(b['reduced_hist'])
        mu=sum(k*v for k,v in z.items());obs=sum(i in A[i]for i in I)
        assert mu==F(b['expected']['exact'])and obs==b['observed']
        mean[g]+=mu;actual[g]+=obs
        M=Counter()
        for k,v in z.items():
            for t,w in H.items():M[k+t]+=v*w
        H=M
    assert H==norm(r['reduced_hist'])
    assert sum(mean.values())==F(r['expected']['exact'])and sum(actual.values())==r['observed']
    assert F(r['p_ge']['exact'])==sum(w for t,w in H.items()if t>=r['observed'])
    assert sorted(b for b,m in mean.items()if actual[b]>m)==r['bifolia_above_expected']
    assert F(r['best_p_ge']['exact'])==H[max(H)]
    return H,mean
def verify_power(r,cal,H,mean):
    cutoff=min(i for i in H if sum(q for t,q in H.items()if t>=i)<=F(1,20))
    assert cutoff==cal['threshold_count']
    D=Counter({(0,0,0):F(1)})
    for g in sorted(mean):
        T=Counter({(0,0):F(1)})
        for b in r['strata_nonzero']:
            if G[b['block'][0]]['bifolium']!=g:continue
            A=b['allowed_columns_zero_based'];n=len(A)
            frozen=sum(len(e)==n for e in A)
            groups=[e for e in A if 0<len(e)<n];u=len(groups)
            v=len(groups[0])if u else 0
            assert all(e==groups[0]for e in groups)
            # k rows occupy k different successful columns.
            # Remaining u-k slots: sample u-k from n-k, of which v-k are successes.
            S=Counter()
            for k in range(u+1):
                for j in range(u-k+1):
                    a=comb(v-k,j)*comb(n-v,u-k-j)
                    if not a:continue
                    prob=F(comb(u,k)*a,comb(n-k,u-k))
                    for (prev,t),w in T.items():S[prev+k,t+frozen+k+j]+=prob*w
            T=S
        W=Counter()
        for (k,t),q in T.items():
            for (K,A,B),w in D.items():W[k+K,A+t,B+int(t>mean[g])]+=q*w
        D=W
    for row in cal['plies']:
        k=row['k'];N=comb(cal['variable_slots'],k)
        assert sum(w for (K,a,b),w in D.items()if K==k)==N
        for j,name in [(0,'count_only'),(3,'count_and_bifolia')]:
            assert sum(w for (K,a,b),w in D.items()if K==k and a>=cutoff and b>=j)/N==F(row[name]['exact'])
        assert sum(w*a for (K,a,b),w in D.items()if K==k)/N==F(row['expected_hits']['exact'])
def verify_input(p,r,cal):
    def ok(s):return bool(re.fullmatch('[a-z]+',s))
    def X(s):return ok(s)and len(s)>=4 and not s.startswith(('o','qo'))
    B=defaultdict(list);D=defaultdict(list);N=Counter();pairs=Counter()
    for line in p.read_text('latin1').splitlines():
        m=re.match(r'^<(.*?)\.(\d+),.P.>\s*(.*)',line)
        if not m:continue
        pg,n,t=m.groups();n=int(n);g=G[pg]['bifolium'];seed=g.startswith('I/')
        t=re.sub(r'<[%$]>','',t.strip())
        t=re.sub(r'^(<![NESW]>)*','',t)
        t=re.sub(r'\[.*?\]|<.*?>','#',t).translate(str.maketrans('','','{}'))
        w=t.split('.')
        N[seed,'lines']+=1
        for i,a in enumerate(w):
            if not ok(a):continue
            if i>0 and ok(w[i-1]):
                N[seed,'neighbors']+=1
                pairs[seed,w[i-1],a]+=1
                if re.fullmatch('o[a-z]{4,}',a)and X(w[i-1]):
                    D[pg,w[i-1],a].append(n);N[seed,'D']+=1
            if i>0 and i+1<len(w)and ok(w[i-1])and ok(w[i+1])and re.fullmatch('qo[a-z]{4,}',a):
                nextw=w[i+1]if X(w[i+1])else ''
                B[pg,w[i-1][-1],len(a)-1,a[-1]].append((n,i+1,a[1:],nextw))
                N[seed,'B']+=1;N[seed,'eligible']+=int(bool(nextw))
    assert (N[False,'lines'],N[False,'D'],N[False,'B'],N[False,'eligible'])==(r['P_lines'],r['XV_occurrences'],r['qV_slots'],r['qV_with_eligible_X'])
    assert (N[True,'neighbors'],N[True,'D'],N[True,'B'])==(cal['I_clean_adjacent_slots'],cal['I_XV'],cal['I_qV_interiors'])
    assert pairs[False,'chos','ockhy']==pairs[False,'qockhy','chos']==0
    assert pairs[True,'chos','ockhy']==pairs[True,'qockhy','chos']==1
    A={tuple(b['block']):b['allowed_columns_zero_based']for b in r['strata_nonzero']};hits=[];seedn=0
    for key,s in B.items():
        pg=key[0]
        if G[pg]['bifolium'].startswith('I/'):
            for n,i,v,x in s:
                if x:seedn+=sum(d!=n for (p,xx,vv),a in D.items()if p==pg for d in a)
            continue
        Z=[[j for j,(_,_,y,_)in enumerate(s)if any(d!=n for d in D.get((pg,x,y),()))]for n,i,v,x in s]
        if any(Z):assert A.pop(key)==Z
        for j,(n,i,v,x)in enumerate(s):
            if j in Z[j]:hits.append((pg,n,i,v,x))
    assert seedn==cal['I_XV_to_qVX_cross_line_comparisons']['all']
    assert not A and sorted(hits)==sorted((t['p'],t['n'],t['field'],t['v'],t['x'])for t in r['hits'])
def verify_positions():
    assert len(P['comparisons'])==11 and len(P['sources'])==12 and len(R['common_anchors'])==8
    assert sum(x['three_editions_same_lines']for x in P['comparisons'])==9
    for item in P['comparisons']:
        a=item['donor'];b=item['reverse']
        assert a['first'].split('.w')[0]!=b['first'].split('.w')[0]
        assert ['q'+a['forms'][1],a['forms'][0]]==b['forms']
        for c in (a,b):
            x,y,u,v=c['crop'];src=P['sources'][c['image']]
            assert 0<=x<u<=int(src['width'])and 0<=y<v<=int(src['height'])
            assert all(w is None or(x<=w[0]<w[2]<=u and y<=w[1]<w[3]<=v)for w in c['ink_xyxy'])
    assert not R['success_criteria_met']
if __name__=='__main__':
    assert sha256((HERE/'PLAN.md').read_bytes()).hexdigest()==R['frozen_plan_sha256']
    for f,r in R['other_quires'].items():
        H,mean=verify_null(r);verify_power(r,C[f]['planted'],H,mean)
        if len(sys.argv)>1:verify_input(Path(sys.argv[1])/f,r,C[f]['availability'])
        print('OK:',f,r['observed'],r['p_ge']['decimal'])
    verify_positions()
    print('OK: provenance, pictured loci, complete finite-sample null and conditional positive controls')

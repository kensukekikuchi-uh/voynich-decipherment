"""Constrained form comparisons only. No lexical target or astronomical reading."""
from slots import *
from itertools import combinations,product
from sources import SOURCES
from functools import lru_cache
import numpy as np
import random
from collections import Counter
SEED=202612150702
def render(w):
    return ''.join('@'+str(ord(c)-0xe000)+';' if 0xe000<=ord(c)<=0xefff else c for c in w)
@lru_cache(None)
def similarity(a,b):
    if a==b:return 1.
    row=list(range(len(b)+1))
    for i,e in enumerate(a,1):
        nxt=[i]
        for j,f in enumerate(b,1):nxt.append(min(nxt[-1]+1,row[j]+1,row[j-1]+(e!=f)))
        row=nxt
    return 1.-row[-1]/max(len(a),len(b))
def normalize(a,code,minlen):
    return [[x for w in g if valid(w) and len(x:=compact(w) if code=='compact' else w)>=minlen] for g in a]
def permutations(n,mode):
    if mode=='D':
        return np.array([[(k+sign*i)%n for i in range(n)] for sign in (1,-1) for k in range(n)])
    return np.random.default_rng(SEED).permuted(np.tile(np.arange(n),(4999,1)),axis=1)
def compare(A,B,match='exact',alphabet='raw',minlen=1):
    A=normalize(A,alphabet,minlen);B=normalize(B,alphabet,minlen)
    n=len(A);assert n==len(B)
    row_n=np.arange(n);d=permutations(n,'D');shuf=permutations(n,'shuffle')
    counts=np.array([[len(x) if y else 0 for y in B] for x in A])
    if match=='exact': obs=np.array([[sum(v in y for v in x) for y in B] for x in A],dtype='float64')
    else:obs=np.array([[sum(max(similarity(v,k) for k in y) for v in x) if y else 0. for y in B] for x in A])
    def score(p):
        c=counts[row_n,p].sum(axis=-1);s=obs[row_n,p].sum(axis=-1)
        rates=np.divide(s,c,out=np.full_like(s,-1.0),where=c>0)
        return s,c,rates
    s,ct,r=score(d)
    if ct[0]==0:return dict(status='no eligible fixed pair',n_A_sizes=list(map(len,A)),n_B_sizes=list(map(len,B)))
    u,cv,w=score(shuf)
    # Reoptimized null: whole body sequence is shuffled, then all eligible
    # geometric rotations/reflections are permitted on each artificial sequence.
    _,_,r2=score(shuf[:,d])
    w2=np.max(r2,axis=1)
    b=np.where(r==r.max())[0][0]
    fixed=float(r[0])
    p=lambda x,k:int((x>=k-1e-9).sum())
    z=dict(alphabet=alphabet,minlen=minlen,metric=match,n_fields=n,
        occupied_A=sum(bool(x) for x in A),occupied_B=sum(bool(x) for x in B),
        physical_totals=[float(s[0]),int(ct[0]),fixed],
        dihedral_n=len(d),dihedral_ge_physical=p(r,fixed),
        best_allowed=list(map(float,[s[b],ct[b],r[b]])),best_dihedral_index=int(b),
        shuffle_fixed_n=len(shuf),shuffle_ge_fixed=p(w,fixed),shuffle_selected_ge_best=p(w2,float(r[b])),
        shuffle_mean_fixed=float(w[w>=0].mean()),
        support=[dict(slot=i+1,query_len=len(x),body_len=len(y),literal_intersection=sorted(set(map(render,set(x)&set(y)))),
                other_slot_literal=sorted(set(map(render,set(x)&set(w for j,v in enumerate(B) if j!=i for w in v)))),
                numerator=float(obs[i,i]),denominator=int(counts[i,i])) for i,(x,y) in enumerate(zip(A,B))],
        all_rates=[[float(ss),int(c),float(v)] for ss,c,v in zip(s,ct,r)])
    assert fixed>=0 and p(r,fixed)>0
    return z
def opening_test(fields,reading):
    # Whole lines are retained; opening sample fixed only for accepted bodies.
    Q=[[reading.get(i,()) for i in a.get('body',[])] for a in fields]
    lines=[tuple(z for z in q if z) for q in Q]
    lines=[q for q in lines if q]
    P=[q[0][0] for q in lines]
    RNG=random.Random(SEED)
    def repeated(v):
        z=Counter(v)
        return sum(i*(i-1)//2 for i in z.values())
    pool=[]
    for q,w in zip(lines,P):
        same=[x for x in q[0] if abs(len(x)-len(w))<=1]
        if len(same)<=1:same=[x for p in q for x in p if abs(len(x)-len(w))<=1]
        pool.append(tuple(same))
    one=[repeated([RNG.choice(p) for p in pool]) for _ in range(4999)]
    def adj(g,whole=True):
        # Predeclare both: repeated 2-word formulas within visible lines, and
        # cross-line pairs within a compartment. Exact within-line sets do not
        # become a spatial finding if all shuffles preserve those lines.
        if whole:
            v=sum(g,())
            return set(zip(v,v[1:]))
        return set(w for line in g for w in zip(line,line[1:]))
    def cross(g,whole):
        c=Counter(w for x in g for w in adj(x,whole))
        return sum(j*(j-1)//2 for j in c.values())
    body_lengths=tuple(map(len,lines));pflat=sum(lines,())
    def null_lines():
        q=list(pflat);RNG.shuffle(q)
        V=[];k=0
        for n in body_lengths:V.append(tuple(q[k:k+n]));k+=n
        return V
    R=[null_lines() for _ in range(4999)]
    rs={}
    for a in [True,False]:
        s=cross(lines,a);null=[cross(q,a) for q in R]
        rs['within_lines_only' if not a else 'including_body_line_join']=dict(obs=s,ge=sum(k>=s for k in null),n=len(null),nullmean=float(np.mean(null)))
    o=repeated(P)
    return dict(n_bodies=len(P),first_word_types=len(set(P)),first_word_pair_repeats=o,
        repeat_ge_4999=sum(v>=o for v in one),repeat_mean_null=float(np.mean(one)),first_matched_pool_sizes=list(map(len,pool)),
        pair_repeats_across_bodies=rs,all_body_words=sum(len(w) for z in lines for w in z))
def train():
    m={k:fit_f67r2(k)['fields'] for k in ['strict','native_sensitivity']}
    out={}
    for edition,variant,mode in product([k for k in SOURCES if k.endswith('.txt')],['primary','last_join'],m):
        if variant!='primary' and edition!='ZL3b-n.txt':continue
        r=read_transcript(edition,first=variant=='primary',split=variant=='primary')
        d=m[mode]
        R={k:[[w for loc in slot.get(k,[]) for w in r.get(loc,())] for slot in d] for k in ('red','body','edge','detached')}
        pair=[('red','body'),('edge','body'),('red','edge')]
        results={}
        for x,y in pair:
            a,b=R[x],R[y];lab=x+'→'+y
            outone={}
            for col,key,minlen in product(['exact','similar'],['raw','compact'],[1,4]):
                if (col,key,minlen) not in [('exact','raw',1),('exact','raw',4),('similar','raw',1),('similar','raw',4),('similar','compact',4)]:continue
                ident=f'{col}/{key}/{minlen}'
                z=compare(a,b,col,key,minlen)
                outone[ident]=z
            results[lab]=outone
        k=edition+'/'+variant+'/'+mode
        out[k]=dict(inside=results,opening=opening_test(d,r),
                    per_slot_counts={k:list(map(len,v)) for k,v in R.items()})
        print(k,{p:tuple(round(q,4) for q in t['exact/raw/1']['physical_totals']) for p,t in results.items()},out[k]['opening']['first_word_pair_repeats'],flush=True)
    return out
def test_held():
    out={}
    for f in ['f68v2','f67r1']:
        for w in (12,16):
            for col in [3,4,5]:
                targets=[CIRC[f]] if f=='f68v2' else [(5,),(6,),(7,),(5,6,7)]
                for rings in targets:
                    if (w,col)!=(12,3) and rings!=CIRC[f]:continue
                    q=held(f,rings,w,col)
                    A=q.pop('label_tokens');B=q.pop('proximal_annulus_tokens')
                    for mode,unit,lim in [('exact','raw',1),('exact','raw',4),('similar','raw',1),('similar','compact',4)]:
                        v=compare(A,B,mode,unit,lim)
                        q.setdefault('comparisons',{})[f'{mode}/{unit}/{lim}']=v
                    name=f'{f}/{w}/'+str(col)+'/'+','.join(map(str,rings))
                    out[name]=q
                    print(name,q['comparisons']['exact/raw/1'].get('physical_totals'),flush=True)
    return out
def control():
    C=json.loads((BASE/'control-41r.json').read_text())
    words=[x[0] for x in C['heading_and_first_visible_abbreviation_in_order']]
    sigs=[x[2] for x in C['heading_and_first_visible_abbreviation_in_order']]
    rn=len(sigs)
    assert len(set(words))==rn==12 and len(set(sigs))==1
    # Synthetic positive for the DIFFERENT question (literal self citation).
    # Add a different heading token to the start of its own body. This is not
    # an observation that the historical body repeats the heading.
    planted=compare([[w.lower()] for w in words],[[w.lower(),'sig'] for w in words])
    assert planted['physical_totals']==[12.,12,1.]
    return dict(real_known_heading_count=rn,n_distinct_headings=len(set(words)),
        first_body_abbreviation_count=dict(Counter(sigs)),shared_first_body_pair_count=rn*(rn-1)//2,
        caveat=C['notes'],planted_headword_echo=planted)
if __name__=='__main__':
    record('audit.json',dict(control=control(),f67r2=train(),held_proximity=test_held(),
        caveat='Rotations preserve headings and whole body packets. For missing roles, eligibility varies appropriately by pairing; denominator stored. Annulus word boxes are partial and co-derived; no physically marked cells in the held circumference.'))

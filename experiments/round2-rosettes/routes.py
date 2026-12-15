"""Frozen geometry in ROUTES.md. Exact finite permutation comparisons; no statistical independence assumed."""
from shared import *
from itertools import permutations
from math import lcm
from collections import Counter
NODES=(1,4,7,8,9,6,3,2)
CIRC=(6,8,11,14,16,20,23,27)
SPANS=((37,),(38,),(31,),(40,),(41,),(42,),(43,44),(46,))
CORNERS=((1,35),(7,34),(9,33),(3,36))
D8={('R' if d==1 else 'M')+str(a):tuple((a+d*i)%8 for i in range(8)) for d in (1,-1) for a in range(8)}
def labels(p,ns):return [w for n in ns for w,x,y in p[n] if valid(w)]
def test(arcs,circ,measure):
    use=measure=='exact4'
    labels=[[w for w in a if len(w)>=4 or not use] for a in arcs]
    rings=[[w for w in a if len(w)>=4 or not use] for a in circ]
    active=[i for i,words in enumerate(labels) if words]
    def score(q,r):
        if measure=='similar':return max(sim(q,w) for w in r)
        return int(q in r)
    def align(words,x,y):
        return sum((max(score(w,x),score(w,y)) for w in words),Fraction(0))/len(words) if words else Fraction(0)
    vals=[[[align(ws,a,b) for b in rings] for a in rings] for ws in labels]
    scale=lcm(*(f.denominator for a in vals for b in a for f in b))
    vals=[[[int(f*scale) for f in b] for b in a] for a in vals]
    def val(p,ii=active):return sum(vals[i][p[i]][p[(i+1)%8]] for i in ii)
    def rate(s,den=active):return round(s/(scale*len(den)),7) if den else None
    train=[i for i in active if i<6];hold=[i for i in active if i>=6]
    obs=val(D8['R0'])
    def contrast(scores):
        stats=Counter(scores);n=sum(stats.values())
        return dict(N=n,mean_score=round(sum(s*k for s,k in stats.items())/(scale*n*len(active)),7),
           tied=stats[obs],strictly_better=sum(k for s,k in stats.items() if s>obs),
           ge_fraction=round(sum(k for s,k in stats.items() if s>=obs)/n,7),best=rate(max(stats)))
    best_train=max(val(p,train) for p in D8.values())
    ties=[k for k,p in D8.items() if val(p,train)==best_train]
    return dict(observed=rate(obs),n_words=sum(map(len,labels)),n_spans=len(active),
        per_span=[rate(val(D8['R0'],[i]),[i]) if i in active else None for i in range(8)],
        D8=contrast([val(p) for p in D8.values()]),S8=contrast(val(p) for p in permutations(range(8))),
        training_winners=ties,
        heldout={k:rate(val(D8[k],hold),hold) for k in ties},
        train_observed=rate(val(D8['R0'],train),train),hold_observed=rate(val(D8['R0'],hold),hold),
        details_D8={k:[rate(val(p,train),train),rate(val(p,hold),hold)] for k,p in D8.items()})
def run():
    p=placa()
    circ=[labels(p,[i]) for i in CIRC]
    center=labels(p,[1])
    arcs=[labels(p,s) for s in SPANS]
    inject=[next(w for w in ring if len(w)>=4 and sum(w in c for c in circ)==1) for ring in circ]
    pos=[a+[inject[(i+1)%8]] for i,a in enumerate(arcs)]
    edges=[]
    for i,words in enumerate(arcs):
        j=(i+1)%8
        edges.append(dict(pair=[NODES[i],NODES[j]],paragraphs=SPANS[i],n=len(words),
            exact_matches=[dict(word=w,all_rings=[NODES[n] for n,r in enumerate(circ) if w in r],
                at_endpoint=w in circ[i] or w in circ[j]) for w in words if any(w in ring for ring in circ)],
            planted=inject[j]))
    corners=[]
    for n,i in CORNERS:
        words=labels(p,[i])
        corners.append(dict(corner=n,paragraph=i,n=len(words),exact_center=[w for w in words if w in center],
            exact_corner=[w for w in words if w in circ[NODES.index(n)]]))
    result=dict(source_credit='Spatial annotation: Alessandro Placa (Uroboro), CC BY 4.0. Underlying ZL3b; see README.',rings=NODES,ring_paragraphs=CIRC,ring_lengths=list(map(len,circ)),
        spans=edges,diagonal_uncertain=corners,S8_note='Topology-destroying reference; exchangeability not assumed.',
        D8_note='Rk: index i -> i+k; Mk: i -> k-i, modulo eight. D8 details = training, held-out side.',
        metrics={key:{m:test(samples,circ,m) for m in ['exact','exact4','similar']} for key,samples in [('observed',arcs),('one_planted_per_span',pos)]})
    assert len(arcs)==8 and len(circ)==8 and all(a for a in arcs)
    assert result['metrics']['one_planted_per_span']['exact']['D8']['strictly_better']==0
    save('routes.json',result)
    for group,tests in result['metrics'].items():
        for m,t in tests.items():
            print(group,m,t['observed'],t['D8'],t['S8'],'winner and hold',t['heldout'])
    print('hits',[(a['pair'],a['exact_matches']) for a in edges if a['exact_matches']]);print(corners)
if __name__=='__main__':run()

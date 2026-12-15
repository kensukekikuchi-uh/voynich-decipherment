"""Implementation checks: exhaustive multiple orbits, cross assignment, and results schema."""
from itertools import combinations,permutations,product
from pathlib import Path
import math,json
import numpy as np
import check as t

# Two classes with distinct coverage. There are no text tokens in this test.
X=np.array([[1,3,1,3,2,5,5,2,5,2],[3,1,3,1,5,2,2,5,2,5]])
active=t.orbit(X)
assert [len(item[0]) for item in active]==[4,6]
mu=X.mean();var=X.var()
edges=[j for j in range(1,X.shape[1]-2)]
groups=[list(combinations(js,k)) for js,lo,hi,k in active]
states=[]
for assignment in product(*groups):
    sample=X.copy()
    for subset,(js,lo,hi,k) in zip(assignment,active):
        for j in js:
            sample[0,j],sample[1,j]=(lo,hi) if j in subset else (hi,lo)
    assert (np.sort(sample,axis=0)==np.sort(X,axis=0)).all()
    assert (np.sort(sample,axis=1)==np.sort(X,axis=1)).all()
    states.append(sample)
assert len(states)==120
means,classes=t.theoretical(X,active)
z=np.array(edges)
expected=((means-mu)[:,z]*(means-mu)[:,z+1]).sum() + 2*sum(
    classes[j][1] for j in edges if classes[j][0]==classes[j+1][0])
def observed(A): return ((A-mu)[:,z]*(A-mu)[:,z+1]).sum()
assert math.isclose(float(expected),float(np.mean([observed(y) for y in states])),abs_tol=1e-12)
rowA=t.Row('f1r',1,False,tuple(map(int,X[0])))
rowB=t.Row('f1r',2,False,tuple(map(int,X[1])))
out=t.within([rowA,rowB],'body',0)
assert out['exposed_edges']==2*len(edges)
assert math.isclose(out['I_obs'],observed(X)/(2*len(edges)*var),abs_tol=1e-12)
assert math.isclose(out['I_null_exact'],expected/(2*len(edges)*var),abs_tol=1e-12)
print('Within: 120 states / 2 classes; both margins invariant; exact exposed-body expectation verified.')

# Three transitions of an exact (2,3) size stratum, plus reverse stratum.
# Rows 1–6 are consecutive but only transitions INTO a marked start are requested.
r=[t.Row('f2r',1,False,(4,2)),t.Row('f2r',2,True,(3,1,4)),t.Row('f2r',3,False,(5,3)),
   t.Row('f2r',4,True,(1,1,2)),t.Row('f2r',5,False,(2,5)),t.Row('f2r',6,True,(4,4,2)),
   t.Row('f2r',10,False,(7,2)),t.Row('f2r',12,True,(6,1,3))]
q=t.cross(r,'start',0)
assert q['strict_ordinal_returns']==5 and q['exposed_returns']==3 and q['active_strata']==1
x,y=[2,3,5],[3,1,4];a=t.sample_stats(r);m=a['len_mean'];v=a['len_variance']
def c(y):return sum((b-m)*(d-m) for b,d in zip(x,y))/(3*v)
assert math.isclose(q['I_obs'],c(y),abs_tol=1e-12)
assert math.isclose(q['I_null_exact'],float(np.mean([c(z) for z in permutations(y)])),abs_tol=1e-12)
print('Cross: 6 exact assignments; known intervening ordinal gap is NOT treated as a return.')

if Path('RESULTS.json').is_file():
    res=json.loads(Path('RESULTS.json').read_text())
    q=res['results']
    assert len(q)==132
    for a in q:
        d=a.get('exposed_edges',a.get('exposed_returns',0))
        if not d:continue
        assert d<=a.get('all_possible_edges',a.get('eligible_returns',0))
        assert abs(a['I_obs']-a['I_null_exact']-a['excess'])<1e-13
        assert 0.<a.get('p_ge_mc',a.get('p_abs_mc',0.))<=1.
    print('Results: 132 rows; denominators and residuals checked.')

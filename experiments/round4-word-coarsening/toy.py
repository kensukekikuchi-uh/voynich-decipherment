"""Tiny brute-force all candidate single-valued codebooks, strong surrogates and ambiguity masks."""
from metrics import *
from itertools import product
from types import SimpleNamespace
def tiny():
    checks=0;true=0;missed=0;example=None;detect=0
    for nA,cells in [(2,[(0,2,[1],True),(2,5,[3,4],False)]),
                     (2,[(0,2,[],True),(2,5,[4],False)]),
                     (3,[(0,3,[1,2],True),(3,4,[],False),(4,5,[],False)])]:
        F=SimpleNamespace(nA=nA,cells=cells)
        ps=[(p,features(F,p))for p in product(range(2),repeat=5)]
        for c in product(range(3),repeat=5):
            cf=features(F,c)
            outputs=[[K[x]for x in c]for K in product(range(2),repeat=3)]
            for p,pf in ps:
                t=trial(F,c,p,cf,pf)
                exact=min(sum(a!=b for a,b in zip(x,p))for x in outputs)
                assert t['paired']['aligned_min']==exact
                n=t['bound']['max_lower'];assert n<=exact
                true+=int(exact==0);checks+=1;detect+=int(n>0)
                if n==0 and exact>0:
                    missed+=1
                    if example is None:example=dict(c=c,p=p,cells=cells,true_errors=exact)
    assert missed>0 and detect>0 and true>0
    return dict(checks=checks,exact_valid=true,unpaired_caught=detect,unpaired_missed=missed,witness=example)
if __name__=='__main__':
    z=tiny();print(z);put(z,'toy.json')

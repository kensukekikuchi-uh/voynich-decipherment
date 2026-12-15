"""Check exact-only votes directly against a permutation's destinations; standard library only."""
from pathlib import Path
import json,itertools
from fractions import Fraction as Q
J=json.loads(Path(__file__).with_name('results.json').read_text());pages=J['panels'];types=J['types']
def check(k):
    D=J[k];where={p:[q for q in D['assignments']if q['loc'].split('.')[0]==p]for p in pages}
    assert len(D['assignments'])==D['labels_total']
    for r in D['rows']:assert r['labels']==len(where[r['panel']])
    def per(i,j):
        pack=where[pages[i]]
        return sum((Q(1,len(pack)*len(q['exact']))for q in pack if pages[j]in q['exact']),Q())
    m=[[per(i,j)for j in range(5)]for i in range(5)]
    assert [[str(x)for x in row]for row in m]==D['matrix']
    seen={(p,row['label'])for p in pages for row in where[p]if p in row['exact']}
    assert len(seen)==D['own_hits']
    for condition in ['all_panels','same_figure_type']:
        d=D[condition];actual=sum(m[i][i]for i in range(5))
        scores=[sum(m[i][j]for i,j in enumerate(pt))for pt in itertools.permutations(range(5))
                if condition=='all_panels'or all(types[i]==types[j] for i,j in enumerate(pt))]
        assert d['observed']==float(actual) and d['ge']==sum(v>=actual for v in scores)
        assert d['n']==len(scores)and d['p']==d['ge']/d['n']
        assert d['best_possible_p']==scores.count(max(scores))/len(scores)
for case in ('agreed','ZL_only','planted'):check(case)
assert J['passes']==False and J['agreed']['own_hits']==J['ZL_only']['own_hits']==0
assert [z['loc']for z in J['agreed']['assignments']if z['exact']]==['f68r1.21']
assert len(J['Q13_training'])==12 and J['planted']['own_hits']==5
print('PASS: 120 + 12 assignments in each of three conditions; no own-panel matches in real material.')

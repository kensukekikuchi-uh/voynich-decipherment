"""Replay aggregate tests offline; --raw reopens all four published transcriptions and injects known heads."""
from analysis import *
from controls import limits,evaluate_any
from placement import estimates
import hashlib,sys
for k in ('locks.txt','margin_locks.txt'):
    for t in Path(k).read_text().splitlines():
        sha,name=t.split();assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha
scans=read('star_plates')
assert len(scans)==24 and set(d['file'] for d in scans[1:])=={k+'.jpg' for k in margins}
assert sum(len(g) for g in margins.values())==324 and all(g==sorted(set(g)) for g in margins.values())
if '--cache' in sys.argv:
    from inventory import C
    for item in scans:assert hashlib.sha256((C/item['file']).read_bytes()).hexdigest()==item['sha256']
x=read('intersections');r=read('results')
assert r==alltests(x)
assert len(r['equal'])==12 and len(r['strict'])==7
z=r['by_source']['ZL']['exact']
assert [z['totals'][k] for k in ('P0','tag','valid0','valid1','valid2')]==[1080,285,276,771,8836]
assert sum(len(margins[k])-x['ZL']['pages'][k]['tag'] for k in ['f108v','f111r','f111v'])==31
for s in x:
    b=r['by_source'][s]
    assert not b['exact']['inside']['any']['nlabels']
    assert all(not b[k]['expanded']['head']['nlabels'] for k in KEYS[:4])
    assert all(not b['exact'][k]['head']['nlabels'] for k in ['inside','expanded','plant'])
    for t in ('inside','expanded'):
        g=labels[s]
        seen=set();fs=set()
        for i,j in g[t+'_strict']:
            assert i not in seen and j not in fs
            seen.add(i);fs.add(j)
            a,b0=g[t][i],g['plant'][j]
            from freeze_labels import fb
            assert abs(a[2]-b0[2])<=1 and a[3]==b0[3] and fb(a[4])==fb(b0[4])
assert z['plant']['any']['nlabels']==55 and z['expanded']['any']['nlabels']==0
c=read('controls')
assert c['paired_power']==limits(13) and c['any_location_diagnostic']==evaluate_any(r)
assert read('placement')==json.loads(json.dumps(estimates()))
if '--raw' in sys.argv:
    from intersections import run
    from controls import injections
    for s in x:
        assert run(s)==x[s]
    assert injections()==c['injected']
print('OK: 23 margin scans, 324 stars, 285 paragraph tags; four transcriptions, tests and placement simulation reproduced.')

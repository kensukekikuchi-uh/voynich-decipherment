"""Check frozen arithmetic; --cache also verifies direct images and live catalogue snapshots."""
import hashlib,json,re,sys
from collections import Counter
from pathlib import Path
import label_counts as lc
def get(name):
    return json.loads(Path(name+'.json').read_text())
ref=get('observations'); v=ref['voynich']; w=ref['wellcome']
assert len(v)==len(set(x[0] for x in v))==16 and len(w)==16
plates=get('plates'); scans={p['file'] for p in plates}
assert len(scans)==len(plates)==28
assert scans=={'M'+k+'.jpg' for k,*_ in w}|{'V'+str(i)+'.jpg' for k,i,*_ in v}
for r in Path('observation_sha256.txt').read_text().splitlines():
    d,name=r.split();assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==d
assert Counter(''.join(x[-2] for x in v))==dict(S=16,P=16,L=11,T=1)
assert sum(x[2] for x in v)==45
assert Counter(''.join(x[-2] for x in w if x[1]=='apparatus'))==dict(C=2,S=3)
assert len([x for x in w if x[1]=='apparatus'])==4 and len([x for x in w if x[1]=='prose'])==9
if '--cache' in sys.argv:
    from cat import C
    all_files=get('catalogs')+get('manifests')+plates+[get('postcheck')]
    for k in all_files:
        f=(C/k['file'])
        assert f.stat().st_size==k['size'] and hashlib.sha256(f.read_bytes()).hexdigest()==k['sha256'],f
    print('verified cache files:',len(all_files))
frozen=get('label_counts')
assert set(frozen)=={'ZL','IT','VT','RF'}
for s,q in lc.Q.items():
    assert list(q)==[x[0] for x in v], (s,list(q))
    assert json.loads(json.dumps(lc.test(q)))==frozen[s]
    assert frozen[s]['repeat']['Lc']['pairs']==0
    for k,a,b,_,_ in ref['matched_pairs']:
        inds=[t for t in q[k]['labels'] if t['t']=='Lc']
        assert len(inds)==next(x[2] for x in v if x[0]==k)
        checked=[]
        for pos in (a,b):
            t=inds[pos-1]
            assert len(t['words'])==len(t['span'])==1 and t['words'][0][0]
            checked.append(t['words'][0][0])
        assert len(set(checked))==2
p=frozen['ZL'];t=p['panels'];f=p['full']
assert sum(x['labels'].get('Lc',0) for x in t.values())==36
assert sum(x['lines'].get('Lc',0) for x in t.values())==40
assert (f['panels'],f['hitsC'],f['nLc'],f['hitsF'],f['nLf'],f['p_two'])==(12,0,30,11,129,.35798144)
print('16 units, 45 drawn candidates, 28 scans. Each transcript reproduces role-specific exact tests and all three unequal within-panel pairs.')

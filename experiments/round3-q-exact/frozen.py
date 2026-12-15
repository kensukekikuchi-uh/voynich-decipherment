"""Freeze rule cells using ZL training sheets only. Empty cells abstain, never guess."""
from pathlib import Path
import sys,hashlib,os,re,json
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',D.parent))
SRC_DIR=ROOT/'round3-q-marker'
sys.path.insert(0,str(SRC_DIR))
assert hashlib.sha256((SRC_DIR/'codec.py').read_bytes()).hexdigest()=='42d52902d287843e8391d1768f51b154cfc0ab1703aa31bdf47031e5911c794c'
from codec import Line,Obs,read,entries,decode,encode,sha,SRC,replace
def put(d,name):return (D/name).write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
def inner(sheet):return int(sha(('q-exact-20261215|'+sheet).encode()),16)%3==1
def fit(z):
    by=defaultdict(Counter)
    for r in z:by[r.a+r.x][r.bit]+=1
    keys={}
    for h,c in by.items():
        if c.total()<30 or 100*max(c.values())<99*c.total():continue
        keys[h]=dict(pred=int(c[1]>c[0]),n=c.total(),ones=c[1])
    return dict(ntrain=len(z),ncontexts=len(by),sheets=sorted({r.sheet for r in z}),cells=keys)
def keys(rows):
    tr=[r for r in rows if r.block=='O']
    z=[r for r in tr if not inner(r.sheet)]
    return {'primary':fit(tr),'internal':fit(z)}
def freeze():
    r,mask=entries(read('ZL'))
    assert mask==json.loads((SRC_DIR/'slots.json').read_text())['ZL']
    return dict(models=keys(r),test_internal=sorted({v.sheet for v in r if v.block=='O'and inner(v.sheet)}))
if __name__=='__main__':
    f=freeze();put(f,'model.json')
    print('model',sha((D/'model.json').read_bytes()),'test',f['test_internal'])
    for k,v in f['models'].items():print(k,v['ntrain'],v['ncontexts'],len(v['cells']))

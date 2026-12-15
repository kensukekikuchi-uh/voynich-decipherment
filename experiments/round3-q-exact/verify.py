"""Standard-library certificate for ZL using just the original transcription plus outputs.
Implements extraction separately and tests all 148 contexts, not a second fitted threshold.
"""
from pathlib import Path
from collections import Counter,defaultdict
import json,sys,re,hashlib
D=Path(__file__).resolve().parent
def verify(s):
    text=s.read_bytes()
    assert hashlib.sha256(text).hexdigest()=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
    data=[]
    for line in text.decode('latin-1').splitlines():
        h=re.match('^<([^,.>]+)>',line)
        if h:
            meta=dict(re.findall(r'\$(\w)=([^ >]+)',line));group=meta['Q']+'/'+meta['B']
            continue
        if not re.match(r'^<f[^.>]+\.\d+,.P0>',line):continue
        raw=line.split('>',1)[1].replace('<->','|').replace('<~>','?')
        for block in re.sub('<[^>]*>','',raw).strip().split('|'):
            cells=block.split('.')
            for prev,targ in zip(cells,cells[1:]):
                if not re.fullmatch('[a-z]+',prev):continue
                m=re.fullmatch('(q?)o([a-z]*)',targ)
                if m:data.append((group,meta.get('L','?'),prev[-1]+(m[2][:1]or '#'),int(bool(m[1]))))
    def count(z):
        c=defaultdict(Counter)
        for _,_,key,y in z:c[key][y]+=1
        return c
    def oracle(z):
        c=count(z)
        return dict(max_markers=sum(v[1]for v in c.values()if v[0]==0),
            irreducible_error_if_every_slot_decoded=sum(min(v[0],v[1])for v in c.values()),
            mixed_cells=sum(bool(v[0]and v[1])for v in c.values()),all_cells=len(c))
    t=json.loads((D/'model.json').read_text());r=json.loads((D/'observed.json').read_text())['ZL']
    out={'oracle_all':oracle(data)}
    assert all(n==r['oracle_all'][key]for key,n in out['oracle_all'].items())
    for target in ('primary','internal'):
        test=lambda k:k[0]in 'MT' if target=='primary'else k in t['test_internal']
        learn=[row for row in data if row[0][0]not in 'MT'and not test(row[0])]
        c=count(learn)
        shots={k:int(v[1]>v[0])for k,v in c.items()if v.total()>=30 and 100*max(v.values())>=99*v.total()}
        assert shots=={k:v['pred'] for k,v in t['models'][target]['cells'].items()}
        groups=out[target]={}
        for label,reported in r[target]['parts'].items():
            z=[row for row in data if test(row[0])and(label==(row[0][0]if target=='primary'else row[1]))]
            rows=[(shots[key],y)for _,_,key,y in z if key in shots]
            q=groups[label]=dict(eligible=len(z),ones=sum(t[-1]for t in z),covered=len(rows),errors=sum(x!=y for x,y in rows),
                                 true_positive=sum(x==y==1 for x,y in rows))
            assert all(reported[k]==n for k,n in q.items())
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    verify(Path(sys.argv[1])if len(sys.argv)>1 else D.parent/'ZL3b-n.txt')

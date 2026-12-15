"""Cross-check the optimized retrospective scores using separate per-pattern
matching and raw count comparisons. No import/exec of third party code."""
from collections import Counter
from pathlib import Path
import json,re,itertools,ast
from replica import blobs,decode_db,dump
from functools import lru_cache
def run():
    b=blobs()
    rules=ast.literal_eval(next(n.value for n in ast.parse(b['py0']).body if type(n)==ast.Assign and n.targets[0].id=='CONCEPTS'))
    patterns=[{k:[re.compile(p,re.I) for p in v[i]] for k,v in rules.items()} for i in [0,1]]
    @lru_cache(None)
    def get(v,i):
        t=re.sub(r"[^0-9a-zāīūṛṝḷḹṃṁḥṅñṭḍṇśṣ\-']+",' ',v.lower())
        t=re.sub(r'\s+',' ',t).strip()
        return tuple(k for k,r in patterns[i].items() if any(p.search(t) for p in r))
    def hit(units,i):
        codes=frozenset(get(' '.join(units),i))
        s=[]
        for t in units:
            for k in get(t,i):
                if not s or k!=s[-1]:s.append(k)
        return codes,tuple(s)
    T=b['txt'].decode(errors='ignore').splitlines()
    W=[hit(re.split(r'\s+',' '.join(T[i:i+3])),1) for i in range(len(T)-2)]
    external=set(r[0] for r in W if len(r[0])>=2)
    all_seq={n:{s[j:j+n] for _,s in W for j in range(len(s)-n+1)} for n in [3,4]}
    L=decode_db(b);z={}
    d=json.load(open('replica.json'))
    for name,cols in [('archive',[2,3,4]),('decode',[2]),('v17',[5]),('gloss',[3,4])]:
        Z=[hit([' '.join(t[j] for j in cols) for t in r],0) for r in L.values()]
        scores=[max(len(v&w) for w in external) for v,s in Z]
        y=z[name]={'U'+str(n):sum(i>=n for i in scores) for n in [3,4,5]}
        for n in [3,4]:
            y['O'+str(n)]=sum(any(s[j:j+n] in all_seq[n] for j in range(len(s)-n+1)) for v,s in Z)
        assert all(v==d['modes'][name][k]['lines'] for k,v in y.items())
        print(name,y,flush=True)
    dump('independent',z)
if __name__=='__main__':run()

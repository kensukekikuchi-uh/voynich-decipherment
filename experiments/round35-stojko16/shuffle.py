"""Within-line order control. Recomputed by the same panel comparison for shuffled records."""
from compare import *
def run():
    provenance()
    t=target()
    slots={f:{p:''.join(x for i,x in rows[:7])for p,rows in transcrit(f)[0].items()if len(rows)>=7}for f in sources}
    rng=random.Random(160716)
    raw={f:{name:[]for name in ['best','f15v','f16v']}for f in sources}
    for i in range(1000):
        seq=[]
        for row in t:
            r=list(row)
            if i:rng.shuffle(r)
            seq.extend(r)
        d=metric(''.join(seq))
        cache={}
        for f,s in slots.items():
            def dist(y):
                if y not in cache:cache[y]=d(y)
                return cache[y]
            best=min(dist(v)for v in s.values());raw[f]['best'].append(best)
            for label in ['f15v','f16v']:
                if label in s:raw[f][label].append(dist(s[label]))
    out={'seed':160716,'n':999}
    for f,s in raw.items():
        out[f]={}
        for key,v in s.items():
            if not v:continue
            a=sorted(v[1:]);hit=sum(u<=v[0]for u in a)
            out[f][key]={'real':v[0],'hist':dict(sorted(collections.Counter(a).items())),'min_med_max':[a[0],a[499],a[-1]],'hits':hit,'pplus1':(hit+1)/1000}
    return out
if __name__=='__main__':print(json.dumps(run(),indent=2))

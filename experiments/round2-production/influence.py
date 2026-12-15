#!/usr/bin/env python3
"""Descriptive, post hoc diagnostics: weighting, per-stratum differences.
Not confirmatory. In particular f79r is extra because it is currently facing f78v."""
from direction import *
def describe(path,n=40):
    pages=cleanwords(path)
    words={pg:[w for j in sorted(x) for w in x[j][0]] for pg,x in pages.items()}
    tr=[txt for pg,txt in words.items() if LOOKUP.get(pg)!=13 and txt]
    counts=co.Counter(w for text in tr for w in set(text))
    def weight(k):return 1+math.log((1+len(tr))/(1+counts.get(k,0)))
    L,R=zip(*make_pairs()[13])
    src=co.Counter(words['f78v'][-n:]);target={}
    for pg in R+('f79r',):
        cs=co.Counter(words[pg][:n]);common=sorted(set(cs)&set(src))
        dot={w:src[w]*cs[w]*weight(w)**2 for w in common}
        total=sum(dot.values())
        target[pg]=dict(types=len(common),jaccard=rnd(len(common)/len(set(cs)|set(src))),
            frequency_cosine=rnd(similarity(src,cs)),binary_idf_cosine=rnd(similarity({k:weight(k) for k in src},{k:weight(k) for k in cs})),
            dot_influence=[dict(eva=k,contribution=rnd(dot[k]/total),left=src[k],right=cs[k]) for k in sorted(dot,key=dot.get,reverse=True)])
    def rank(metric):
        s=target['f81r'][metric];return dict(rank=1+sum(target[r][metric]>s for r in R),ties=sum(target[r][metric]==s for r in R))
    return dict(scores=target,spout_rank={n:rank(n) for n in ['types','jaccard','frequency_cosine','binary_idf_cosine']})
def split(q):
    out={}
    for group,v in q.items():
        a={}
        for st in v['retained']:
            x=st['leaf_spreads'];n=len(x)
            d=orderrank(np.negative(np.asarray(st['rate_difference'])))
            e=orderrank(np.asarray(st['rare_cosine']))
            key=str(st['quire'])+'_'+st['hand']
            a[key]=dict(pairs=n,abs_rate=rnd(-d['mean']),abs_nonpair=rnd(-d['alternative_nonmatching']),
                similarity=e['mean'],similarity_nonpair=e['alternative_nonmatching'])
        out[group]=a
    return out
def main():
    agg={t:describe(transfile(t)) for t in FILES}
    matrix=split(json.loads((ROOT/'pairs.json').read_text())['physical'])
    print({t:r['spout_rank'] for t,r in agg.items()})
    print(matrix['zl_raw'])
    (ROOT/'influence.json').write_text(json.dumps(dict(lexicon=agg,groups=matrix),indent=1,allow_nan=False)+'\n')
if __name__=='__main__':main()


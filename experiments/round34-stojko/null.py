"""Fixed seed per challenge. Unaltered IVTFF inputs. Do not pool three related editions."""
from check import *
n=999; seed=181805
def trial():
    data,_=texts()
    allpanels=[]
    for src in sources:
        by,_=transcrit(src)
        allpanels.append({name:''.join(x for idx,x in rows) for name,rows in by.items()})
    ans={}
    for wanted in ('f5v','f18r'):
        rows=data[wanted]; real=''.join(rows)
        rng=random.Random(seed)
        logs={s:[]for s in sources}
        indexes=[]
        for pages in allpanels:
            others=sorted([x for p,x in pages.items() if p!=wanted],key=lambda v:abs(len(v)-len(real)))
            indexes.append((pages[wanted],[(abs(len(x)-len(real)),x)for x in others]))
        for k in range(n+1):
            scrambled=[]
            for row in rows:
                v=list(row)
                if k>0:rng.shuffle(v)
                scrambled.extend(v)
            pat=''.join(scrambled)
            distance=metric(pat)
            cached={}
            for src,(same,other)in zip(sources,indexes):
                base=best=distance(same)
                for lower_bound,s in other:
                    if lower_bound>=best:break
                    if s in cached:v=cached[s]
                    else:v=cached[s]=distance(s)
                    best=min(best,v)
                logs[src].append([base,best])
        for src,L in logs.items():
            q=ans.setdefault(wanted,{}).setdefault(src,{})
            for c,label in enumerate(('named','any')):
                vals=[x[c]for x in L]
                raw=vals[0];null=sorted(vals[1:]);hit=sum(v<=raw for v in null)
                q[label]={'distance':raw,'null_range_and_median':[null[0],null[n//2],null[-1]],'null_hist':dict(sorted(collections.Counter(null).items())),'as_good':hit,'adjusted_p_within_order':(1+hit)/(1+n)}
    return ans
if __name__=='__main__':
    print(json.dumps({'seed':seed,'replicates':n,'controls':trial()},indent=2))

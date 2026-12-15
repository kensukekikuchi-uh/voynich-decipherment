"""Paired sign and stratified hypergeometric head-position tests."""
from math import comb
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import json
def read(s):
    return json.loads(Path(s+'.json').read_text())
KEYS=('exact','replace_first','replace_last','extra_initial','prefix3')
labels=read('frozen_lists')
margins=read('margins')
def locations(x):
    return [k for k,v in x['pages'].items() if v['tag']==len(margins[k])]
def sets(s):
    j=labels[s];C=j['expanded'];F=j['plant']
    return {'inside':[C.index(x) for x in j['inside']],'expanded':list(range(len(C))),'plant':list(range(len(C),len(C)+len(F)))}
def ordered(ids,events,which):
    rows=[z for z in events if (z[3]==which or which==-1) and not ids.isdisjoint(z[-1])]
    hit=set().union(*(z[-1] for z in rows))&ids
    return dict(nlabels=len(hit),npos=len(rows),ids=sorted(hit))
def pair_test(p,m):
    n=p+m
    return round(sum(comb(n,j) for j in range(p,n+1))/(2**n),8)
def paired(s,name,hits,how):
    ids=sets(s)
    pairs=labels[s][name+'_'+how]
    c=Counter((ids[name][i] in hits,ids['plant'][j] in hits) for i,j in pairs)
    a,b=c[True,False],c[False,True]
    return dict(pairs=len(pairs),vessel_only=a,plant_only=b,both=c[True,True],p_right=pair_test(a,b))
def condition(events,ids):
    groups=defaultdict(Counter)
    for k,n,j,r,p,f,l,t in events:
        if r==2:continue
        groups[k,p,f,l][int(r==0),int(not ids.isdisjoint(t))]+=1
    dst=[Fraction(1)];nobs=0;nonfixed=swapheads=swaptokens=0
    for c in groups.values():
        n=sum(c.values());a=c[1,1];h=a+c[0,1];m=a+c[1,0]
        nobs+=a;d=min(h,m)
        if 0<m<n:
            swapheads+=m;swaptokens+=n
            if 0<h<n:nonfixed+=1
        out=[Fraction(0)]*(len(dst)+d)
        for j in range(max(0,m+h-n),d+1):
            p=Fraction(comb(h,j)*comb(n-h,m-j),comb(n,m))
            for i,q in enumerate(dst):out[i+j]+=q*p
        dst=out
    assert sum(dst)==1
    return dict(n_heads_observed=nobs,expected=round(float(sum(i*p for i,p in enumerate(dst))),8),
                n_exchangeable_heads=swapheads,n_exchangeable_line_starts=swaptokens,informative_strata=nonfixed,p_right=round(float(sum(dst[nobs:])),8))
def evaluate(s,x,det=0,pages=None,keep_details=False):
    if pages is None:pages=list(x['pages'])
    ids=sets(s)
    ev=[(*a,set(z[det])) for *a,z in x['rows'] if a[0] in pages and (a[3]!=2 or z[det])]
    result={}
    first=set().union(*(z[-1] for z in ev if z[3]==0))
    n=Counter()
    for k in pages:n.update(x['pages'][k])
    result['totals']=dict(n)
    for g,i in ids.items():
        cur=set(i);a={out:ordered(cur,ev,v) for out,v in [('head',0),('other_line',1),('internal',2),('any',-1)]}
        if not keep_details:
            for q in a.values(): q.pop('ids')
        if g!='plant':
            a['strict']=paired(s,g,first,'strict');a['relaxed']=paired(s,g,first,'relaxed')
            a['strata']=condition(ev,cur)
            if keep_details:
                a['where']=[[k,r,j+1,z,sorted(q&cur)] for k,r,j,z,_,_,_,q in ev if q&cur]
        result[g]=a
    return result
def alltests(data):
    reliable=locations(data['ZL'])
    strict=[p for p in reliable if p not in {'f105r','f113r','f114r','f114v','f115r'}]
    output={'equal':reliable,'strict':strict,'by_source':{}}
    for s,x in data.items():
        d={k:evaluate(s,x,i,keep_details=(i<4)) for i,k in enumerate(KEYS)}
        d['equal']=evaluate(s,x,0,reliable);d['conservative']=evaluate(s,x,0,strict)
        output['by_source'][s]=d
    return output
if __name__=='__main__':
    y=alltests(read('intersections'))
    Path('results.json').write_text(json.dumps(y,separators=(',',':'))+'\n')
    for s,q in y['by_source'].items():
        a=q['exact']
        print(s,a['totals'])
        print('counts head/line/internal/any matched labels',[(k,*[a[k][j]['nlabels'] for j in ('head','other_line','internal','any')]) for k in ['inside','expanded','plant']])
        print(a['inside']['strict'],a['inside']['strata'])
    for k,v in y['by_source']['ZL'].items():
        print(k,[(g,v[g]['head']['nlabels'],v[g]['any']['nlabels']) for g in ['inside','expanded','plant']])

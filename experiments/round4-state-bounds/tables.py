"""Public summary derived from stored profile tables only; standard library."""
import math,json
from itertools import accumulate
from bisect import bisect_left
from pathlib import Path
from functools import lru_cache
HERE=Path(__file__).resolve().parent
def load(k):return json.loads((HERE/(k+'.json')).read_text())
def points(a):
    hist={int(k):n for k,n in a['frequencies'].items()}
    return list(accumulate([v for v,n in sorted(hist.items(),reverse=True)for _ in range(n)]))
def bounds(x,y):
    def test(a,b):
        assert a[-1]==b[-1]
        q=max(0,max((v-b[(2*r)-1]for r,v in enumerate(a[:len(b)//2],1)),default=0))
        l=1
        for i,u in enumerate(a,1):
            if l*i>=len(b):break
            if b[l*i-1]<u:l=max(l,(bisect_left(b,u)+i)//i)
        assert q==0 if l<=2 else q>=1
        return q,l
    u,v=test(x,y);a,b=test(y,x)
    return dict(forward=u,reverse=a,minimum_edits=max(u,a),necessary_states=max(v,b))
def minmax(u):
    return [min(u),max(u)]
def tab():
    A=load('audit');V=load('cipher_profiles');R=load('reference_profiles')
    names=[s for s in R if not s.endswith('-expand')]
    assert len(names)==8 and len(R)==14 and len(V)==12
    out={};stats={}
    for cod,g in V.items():
        for p,z in g['conditions'].items():
            for a,b in zip(z['draws'],A['cipher'][cod]['samples'][p]):assert a['empirical']==b['H']
    for n,g in R.items():
        for p,z in g['conditions'].items():
            for a,b in zip(z['draws'],A['reference'][n]['samples'][p]):assert a['empirical']==b['H']
    for pat in ('00','01','10','000','001','010','100'):
        def rows(g):return [u for t in g.values()for u in t['conditions'][pat]['draws']]
        pairs={k:points(A['reference'][k]['samples'][pat][0]) for k in names}
        r0={k:R[k]['conditions'][pat]['draws'][0]['empirical']for k in names}
        ref=[r['empirical']for r in rows(R)]
        ve=rows(V)
        tenall=[points(h)[9]for t in A['cipher'].values()for h in t['samples'][pat]]
        twentyall=[points(h)[19]for t in A['reference'].values()for h in t['samples'][pat]]
        allvals=dict(vms_any_max=max(x['general_upper']for x in ve),vms_switch_max=max(x['sharp_upper']for x in ve),
             reference_all_range=minmax(ref),all10=minmax(tenall),all20=minmax(twentyall),
             n_cipher=len(tenall),n_reference=len(twentyall))
        cur=out[pat]=dict(reference_main=r0,ref_range=minmax(list(r0.values())),
                       ref_top20={k:v[19]for k,v in pairs.items()},sensitivity=allvals)
        for region in ('M','T'):
            k='ZL-grouped-'+region
            h=V[k]['conditions'][pat]['draws'][0];v=points(A['cipher'][k]['samples'][pat][0])
            b={n:bounds(v,y)for n,y in pairs.items()}
            vv=V[k]['conditions'][pat]['draws']
            more10=[points(h)[9]for h in A['cipher'][k]['samples'][pat]]
            cur[region]=dict(top10=v[9],n=v[-1],top10range=minmax(more10),
                empirical=h['empirical'],any=h['general_upper'],switch=h['sharp_upper'],
                allowed_generic=[s for s in names if abs(h['empirical']-r0[s])<=1],
                allowed_context=[s for s in names if h['conditional_given_state']<=r0[s]<=h['sharp_upper']],
                by_ref=b,
                min_deficit=min(q['minimum_edits']for q in b.values()),
                min_states=min(q['necessary_states']for q in b.values()),
                all_draw_max=max(h['general_upper'] for h in vv))
        print(pat,[(x,cur[x]['top10'],cur[x]['min_deficit'],cur[x]['min_states'],len(cur[x]['allowed_generic']),len(cur[x]['allowed_context']))for x in ('M','T')],
            'main ref20',min(t[19]for t in pairs.values()),max(t[19]for t in pairs.values()),'all',allvals['all10'],allvals['all20'])
    for mode in ('normal','cycle'):
        stats[mode]={}
        for tag,test in A[mode].items():
            q=[x for vals in test['samples'].values()for x in vals]
            stats[mode][tag]=dict(altered=test['altered'],n_trials=len(q),
                 change=minmax([a['change']for a in q]),K=max(a['min_K']for a in q))
        print(mode,stats[mode])
    obj=dict(primary_and_sensitivity=out,positive_control=stats)
    (HERE/'tables.json').write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':tab()

"""Stdlib exact-rank verifier for saved pair loss matrices (not a model retraining).
Validate that every table is a permutation, strata are unchanged, and recompute each
main loss and exact reassignment rank without using NumPy or the solver.
"""
from pathlib import Path
import json,hashlib,itertools,math,bisect,sys
if not __debug__:raise SystemExit('Use with assertions')
D=Path(__file__).resolve().parent
ABC='abcdefghilmnopqrstuvxyz'
def loaded(f):return json.loads((D/(f+'.json')).read_text())
def replay(matrices,reference,loss_key='matched',off_key='off_diagonal'):
    candidates=[];n=0;observed=0;hits=0.;false=0.
    for m in matrices:
        k=len(m);assert k>1 and all(len(r)==k for r in m)
        n+=k
        for i in range(k):
            hits+=m[i][i]
            false+=sum(m[i][j]for j in range(k)if j!=i)/(k-1)
        a=[[round(x*10**9)for x in row]for row in m]
        observed+=sum(a[i][i]for i in range(k))
        candidates.append([sum(a[i][j]for i,j in enumerate(p))for p in itertools.permutations(range(k))])
    assert n==reference['pairs']
    for key,v in [(loss_key,hits/n),(off_key,false/n),('gain',(false-hits)/n)]:
        assert abs(reference[key]-v)<1e-9
    # Partition by balanced factor sizes. Count complementary thresholds by binary search.
    a,b=[0],[0]
    for v in sorted(candidates,key=len,reverse=True):
        if len(a)>len(b):a,b=b,a
        a=[s+t for s in a for t in v]
    a.sort()
    lower=sum(bisect.bisect_left(a,observed-s)for s in b)
    eq=sum(bisect.bisect_right(a,observed-s)for s in b)-lower
    p=(lower+eq)/(len(a)*len(b))
    r=reference['permutation']
    assert r['strictly_better']==lower and r['equal']==eq and r['assignments']==len(a)*len(b)
    assert abs(r['p_better_or_equal']-p)<1e-15
    return n,p
def verify():
    assert hashlib.sha256((D/'design.json').read_bytes()).hexdigest()=='05baf91c78ab4822865703a4bdcf3725f1bcbae04b535e04111f6682fccb2f91'
    plans=loaded('design');results=loaded('outcome');resid=loaded('residual')
    summary={};count=0
    for mode,plan in plans.items():
        allcases=loaded(mode)
        for code,z in allcases.items():
            groups=z['groups']
            assert [g['design']for g in groups]==plan['strata']
            for g in groups:
                d=g['design'];left=d['left'];right=d['right']
                assert set(g['keys'])==set(left) and not set(right)&set(left)
                for p,v in g['keys'].items():
                    assert len(v['runs'])==12 and v['runs'][0]==v['best']
                    assert all(sorted(a)==sorted(ABC)for a in v['runs'])
                    assert v['source_count']==d['training']
                if z['synthetic']:
                    u=z['synthetic']
                    match=lambda p:u[p]['hidden_key']
                    for a,b in zip(left,right):
                        assert (match(a)==match(b))==(code!='severed')
                    assert len(set(map(match,left)))==(1 if code=='shared'else len(left))
            for tag in ('whole','novel','boundary'):
                ms=[g[tag]['matrix']for g in groups]
                n,p=replay(ms,results[mode][code][tag]);count+=1
                if code=='manuscript'and tag=='whole':summary[mode]=dict(pairs=n,p=p)
                y=resid[mode][code];ms=[]
                for g,r in zip(groups,y['adjustment']):
                    assert g['design']==r['design']
                    a=r[tag]['matrix'];b=r[tag]['null']
                    assert all(abs(a[i][j]+b[i][j]-v)<1e-10 for i,row in enumerate(g[tag]['matrix'])for j,v in enumerate(row))
                    ms.append(a)
                replay(ms,y['summary'][tag]);count+=1
    joint=loaded('across');perm=loaded('heldout_shuffle')
    for name,z in joint.items():
        for tag,pack in z.items():
            for field,signal in [('raw','matrix'),('residual','residual')]:
                for typ,ways in [('same',('ii','oo')),('across',('io','oi')),('all',('ii','oo','io','oi'))]:
                    ms=[]
                    for g in pack['groups']:
                        v=g['detail'];k=len(g['sheet_left'])
                        ms.append([[sum(v[p][signal][i][j]for p in ways)/len(ways)for j in range(k)]for i in range(k)])
                    summary_cell=pack['summary'][field][typ]
                    replay(ms,summary_cell,'matched','alternative');count+=1
                    if name in perm and field=='raw' and typ!='all':
                        for null in perm[name].values():
                            j=null[tag][typ];assert j['replicates']==999
                            assert abs(j['observed']-summary_cell['gain'])<1e-10
                            assert abs(j['excess']-j['observed']+j['shuffled_mean'])<1e-10
    summary['permutation_rank_checks']=count
    print(json.dumps(summary,indent=2))
if __name__=='__main__':verify()

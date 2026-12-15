"""Report power limits and procedural target-injection controls. No raw input is modified."""
from analysis import *
def probability(n,k,p):
    return round(sum(comb(n,x)*p**x*(1-p)**(n-x) for x in range(k,n+1)),7)
def limits(n):
    return {str(z):dict(at_least_one=probability(n,1,z),at_least_five=probability(n,5,z)) for z in (.05,.1,.2,.25,.5,.75,1)}
def evaluate_any(d):
    extra={}
    for s,x in d['by_source'].items():
        exact=x['exact'];ids=set(exact['expanded']['any']['ids']+exact['plant']['any']['ids'])
        extra[s]={'background_zero':{g:sum(row[4]==0 for row in labels[s][g]) for g in ('inside','expanded','plant')},
                   'pair_and_any':{g:paired(s,g,ids,'strict') for g in ('inside','expanded')}}
    return extra
def injections():
    from intersections import run,compare_index
    lookup=compare_index(['darchae','chotaly','ealckhdy'])
    assert lookup('darchae')[0]==[0] and not lookup('darchae')[1] and not lookup('darchae')[2]
    assert lookup('potaly')[1]==[1]
    assert lookup('ealckhdo')[2]==[2]
    assert lookup('qdarchae')[3]==[0]
    assert lookup('daraiin')[4]==[0]
    assert not any(lookup('oodd'))
    out={}
    for n in (1,5,13):
        idx=sets('ZL')['inside'][:n]
        reduced=run('ZL',idx)
        a=evaluate('ZL',reduced,keep_details=True)['inside']
        assert a['head']['ids']==idx
        out[str(n)]=dict(found=a['head']['nlabels'],paired=a['strict'],strata=a['strata'])
    return out
def main():
    z=read('results')
    fixed=dict(assumption='13 independent possible vessel recoveries, discordant plant controls never hit; optimistic power for paired test alone; no actual estimated success probability.',paired_power=limits(13),any_location_diagnostic=evaluate_any(z),injected=injections())
    print(fixed['injected']);print(fixed['paired_power'])
    Path('controls.json').write_text(json.dumps(fixed,indent=2)+'\n')
if __name__=='__main__':main()

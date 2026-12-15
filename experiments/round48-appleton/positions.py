"""Conditional location test. Exact arithmetic, not a byte/line frequency test."""
from common import *
from fractions import Fraction
def events(v,join,late):
    rows=[(r,r.words(join)) for r in records(v) if r.kind=='P0' and (not late or r.late)]
    eligible=[(r,w)for r,w in rows if len(w)>=2 and all(map(simple,w))]
    return rows,eligible
def bernoulli(counter,z):
    # integer polynomial for the distribution of a sum of independent
    # indicators under uniform within-row permutations.
    coeff=[1];denom=1
    for (n,m),ct in sorted(counter.items()):
        if m==0:continue
        for _ in range(ct):
            denom*=n
            coeff=[(n-m)*x+m*y for x,y in zip(coeff+[0],[0]+coeff)]
    assert sum(coeff)==denom and 0<=z<len(coeff)
    return dict(le=float(Fraction(sum(coeff[:z+1]),denom)),ge=float(Fraction(sum(coeff[z:]),denom)),
                thresholdCompare=80*sum(coeff[z:])<=denom)
def assess(eligible,start,paragraph):
    if paragraph:
        marked=[(r,w)for r,w in eligible if (r.begin if start else r.end)]
    else:marked=eligible
    if not marked:return None
    name={'daiin','dain'} if start else {'chol'}
    ks=Counter();att=[]; byf=defaultdict(lambda:[0,0])
    for r,w in marked:
        m=sum(t in name for t in w)
        ks[len(w),m]+=1
        byf[r.face][0]+=m
        if w[0 if start else -1]in name:
            att.append(r.loc);byf[r.face][1]+=1
    ex=sum(Fraction(m*ct,n)for (n,m),ct in ks.items())
    occurrences=sum(m*ct for (n,m),ct in ks.items())
    rate=float(Fraction(len(att),occurrences)) if occurrences else None
    return dict(nRows=len(marked),nWords=sum(n*ct for (n,m),ct in ks.items()),
                nOccurrences=occurrences,observed=len(att),expected=float(ex),rate=rate,
                ratio=float(len(att)/ex)if ex else None,positionWitness=att,
                distribution=[[n,m,ct]for (n,m),ct in sorted(ks.items())],
                p=bernoulli(ks,len(att)))
def check():
    # Independent exact enumeration at fixed row frequencies.
    trial=0
    for a,b,c in product(range(1,4),repeat=3):
        scores=Counter((i<a)+(j<b)+(k<c)for i in range(4)for j in range(3)for k in range(5))
        d=Counter([(4,a),(3,b),(5,c)])
        for z in range(4):
            p=bernoulli(d,z)
            assert p['ge']==sum(q for v,q in scores.items()if v>=z)/60
            assert p['le']==sum(q for v,q in scores.items()if v<=z)/60
            trial+=1
    return trial
def main():
    verify()
    result={'tests':check()}
    for v in editions[:-1]:
        for join in (False,True):
            for late in (False,True):
                rows,eligible=events(v,join,late)
                key=v+('/join' if join else '/split')+('/later' if late else '/all')
                out=dict(P0records=len(rows),eligible=len(eligible))
                for start,paragraph in product((True,False),repeat=2):
                    tag=('par'if paragraph else 'line')+('Start'if start else 'End')
                    out[tag]=assess(eligible,start,paragraph)
                result[key]=out
                if late and not join:
                    print(key,len(rows),len(eligible),[(k,x['observed'],x['nOccurrences'],round(x['expected'],2),round(x['p']['ge'],5),round(x['p']['le'],5))for k,x in out.items() if isinstance(x,dict)])
    store('positions.json',result)
if __name__=='__main__':main()

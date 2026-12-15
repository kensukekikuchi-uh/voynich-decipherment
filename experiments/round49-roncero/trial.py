"""Exact, conditional phase tests on ordinal paragraphs, no smoothing. No assignment on unequal faces here."""
from tokens import *
from math import lcm
def report(q):
    if q is None:return None
    return dict(exact=str(q),decimal=float(q))
def consensus():
    return json.loads(Path('colors.json').read_text())['colors']
def values(pp,k,presence=False):
    return [Q(int(p['counts'][k]>0)) if presence else Q(p['counts'][k],p['n'])for p in pp]
def contrast(stars,x,target):
    other='S' if target=='H'else 'H'
    assert len(stars)==len(x)
    if not (target in stars and other in stars):return None
    return (sum(z for t,z in zip(stars,x)if t==target)/stars.count(target)
           -sum(z for t,z in zip(stars,x)if t==other)/stars.count(other))
def displays(ss,pp,k):
    out={}
    for tag in ('S','H','?'):
        a=[p for s,p in zip(ss,pp)if s==tag]
        den=sum(t['n']for t in a)
        total=sum(t['counts'][k]for t in a)
        out[tag]=dict(paragraphs=len(a),occurrences=total,nonzero=sum(t['counts'][k]>0 for t in a),
             readable=den,missing=sum(t['missing']for t in a),micro=total/den if den else None,
             macro=float(sum(values(a,k))/len(a))if a else None)
    return out
def shifts(ss,x,target):
    return [contrast(ss[k:]+ss[:k],x,target) for k in range(len(ss))]
def rotation(ss,xx,target):
    d=[shifts(s,x,target)for s,x in zip(ss,xx)]
    if any(a[0] is None for a in d):return None
    den=lcm(*(v.denominator for v in chain.from_iterable(d)))
    raw=[[int(v*den)for v in rr]for rr in d]
    # Integer sums preserve both ties and sign exactly.
    c=Counter(sum(x)for x in product(*raw))
    n=sum(c.values());z=sum(rr[0]for rr in raw)
    ge=sum(m for k,m in c.items()if k>=z)
    assert n==mathprod(len(s)for s in ss)
    return dict(actual=report(Q(z,den*len(ss))),trials=n,tie=c[z],atLeast=ge,
                p=report(Q(ge,n)),cutoff=40*ge<=n,positive=z>0,
                minimum=report(Q(min(c),den*len(ss))),maximum=report(Q(max(c),den*len(ss))),
                uniqueScores=len(c),single=[report(v[0])for v in d])
def mathprod(xs):
    p=1
    for x in xs:p*=x
    return p
def candidates(ss):
    n=sum(s.count('?') for s in ss); assert n<=12
    for alt in product('HS',repeat=n):
        it=iter(alt)
        yield ''.join(alt),[''.join(next(it)if y=='?'else y for y in s)for s in ss]
def trial(pp,sc,k):
    target=direction(k)
    out={}
    for face,r in pp.items():
        s=sc[face]
        if len(r)!=len(s):continue
        x=values(r,k)
        out[face]=dict(stars=s,detail=displays(s,r,k),score=report(contrast(s,x,target)),
                          presence=report(contrast(s,values(r,k,True),target)),
                          phaseScores=[report(g)for g in shifts(s,x,target)])
    return out
def avg(v):
    return sum(v,Q())/len(v)if v else None
def pool(fs,pp,cc,k,test=False,complete=False):
    eligible=[f for f in fs if len(pp[f])==len(cc[f])]
    ff=[f for f in eligible if 'S'in cc[f]and 'H'in cc[f]]
    ss=[cc[f]for f in ff]
    x=[values(pp[f],k)for f in ff]
    p=[values(pp[f],k,True)for f in ff]
    target=direction(k)
    fun=lambda labels,days:avg([contrast(s,v,target)for s,v in zip(labels,days)])
    detail=displays(''.join(ss),list(chain.from_iterable(pp[f]for f in ff)),k)
    out=dict(faces=ff,excluded=[f for f in fs if f not in ff],detail=detail,
        score=report(fun(ss,x)),meanPresence=report(fun(ss,p)))
    if test and ff and len(ff)==len(fs):
        out['rotation']=rotation(ss,x,target)
        out['presenceRotation']=rotation(ss,p,target)
    if complete and ff:
        alts={a:report(fun(s,x))for a,s in candidates(ss)}
        out['completionScores']=alts
        if test and len(ff)==len(fs):
            out['completionPhases']={a:rotation(s,x,target)for a,s in candidates(ss)}
    return out
def controls(cc):
    ss=[cc[f]for f in held]
    # Toy carrier deliberately distinguishes directions on the known eligible positions.
    xx=[[Q(int(s=='H')) for s in y]for y in ss]
    hh=rotation(ss,xx,'H');gg=rotation(ss,xx,'S')
    z=rotation(ss,[[Q(1,4)]*len(y) for y in ss],'H')
    assert hh['positive'] and hh['actual']['decimal']==1 and hh['cutoff']
    assert not gg['positive'] and gg['p']['decimal']==1
    assert z['tie']==z['trials'] and z['p']['decimal']==1
    # Direct brute force independent of the common-denominator calculation on small carriers.
    tests=0
    for n in range(2,6):
        for m in range(2,6):
            st=['SH'+'?'*(n-2),'HS'+'S'*(m-2)]
            xs=[[Q(i+1,j+1)for i in range(j)]for j in (n,m)]
            for a in 'SH':
                scores=[]
                for i in range(n):
                    for j in range(m):
                        t=[st[0][i:]+st[0][:i],st[1][j:]+st[1][:j]]
                        scores.append(avg([contrast(y,x,a)for y,x in zip(t,xs)]))
                y=rotation(st,xs,a)
                assert y['atLeast']==sum(k>=scores[0]for k in scores)
                assert y['tie']==scores.count(scores[0]);tests+=1
    return dict(declared=hh,reverse=gg,equal=z,small=tests)
def main():
    verify()
    colors=consensus();cc=colors['both'];out={'controls':controls(cc)}
    for v,j in product(trans,(False,True)):
        kk=key(v,j);pp={f:paragraphs(f,v,j)for f in X}
        rec={}
        for k in codes:
            group={'primary':pool(held,pp,cc,k,True,True),
                   'unflaggedVerso':pool(unflagged,pp,cc,k),
                   'f113':pool(held[:2],pp,cc,k),'f115':pool(held[2:],pp,cc,k),
                   'no104r':pool([f for f in equal if f!='f104r'],pp,cc,k),
                   'equal':pool(equal,pp,cc,k),'clean7':pool(clean7,pp,cc,k)}
            if k in ('A','B') and v=='ZL'and not j:
                group['expandedCompletions']=pool(equal,pp,cc,k,False,True)
                group['labels']={m:pool(held,pp,c,k,True)for m,c in colors.items()if m not in ('detail','both')}
                group['allRonly']=pool(equal,pp,colors['Ronly'],k)
            rec[k]=dict(groups=group,faces=trial(pp,cc,k))
            if not j:
                e=group['primary'];p=e['rotation']
                print(v,k,'H/S',[(q,e['detail'][q]['paragraphs'],e['detail'][q]['occurrences'],
                           e['detail'][q]['readable'],e['detail'][q]['nonzero'])for q in 'HS'],
                    'obs',round(p['actual']['decimal'],5),p['atLeast'],p['trials'],p['tie'],
                    'unflagged',round(group['unflaggedVerso']['score']['decimal'],5))
        out[kk]=rec
    checks={}
    for k in ('A','B'):
        def grp(v):return out[v+'/split'][k]['groups']
        r=grp('ZL')['primary']['rotation']
        checks[k]=dict(originalRightTail=r['cutoff']and r['positive'],ITPositive=grp('IT')['primary']['rotation']['positive'],
                    versoPositive=grp('ZL')['unflaggedVerso']['score']['decimal']>0)
    out['checks']=checks;out['advance']=all(all(g.values())for g in checks.values())
    store('trial.json',out)
if __name__=='__main__':main()

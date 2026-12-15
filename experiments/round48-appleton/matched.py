"""Condition on each line's actual starting/ending letter, then length too."""
from common import *
from positions import events,bernoulli
from fractions import Fraction
def estimate(rows,start,paragraph,bylength):
    role=1 if start else 7
    slot=0 if start else -1
    nrows=nedge=nobs=variable=0;coeff=Counter()
    for r,w in rows:
        if paragraph and not (r.begin if start else r.end):continue
        nrows+=1
        t=w[slot]
        if t[slot]!=('d' if start else 'l'):
            coeff[1,0]+=1
            continue
        nedge+=1
        options=[z for z in w if z[slot]==t[slot]and(not bylength or len(z)==len(t))]
        n=len(options)
        m=sum(cls.get(z)==role for z in options)
        assert 0<=m<=n and n>0
        nobs+=int(cls.get(t)==role)
        variable+=int(0<m<n)
        coeff[n,m]+=1
    if not nrows:return None
    expectation=sum(Fraction(m*k,n)for (n,m),k in coeff.items())
    return dict(n=nrows,edgeEligible=nedge,variable=variable,expected=float(expectation),
                actual=nobs,conditionalTail=bernoulli(coeff,nobs))
def main():
    verify()
    pic=D/'m19imgs/f7v.jpg'
    assert hashlib.sha256(pic.read_bytes()).hexdigest()=='81fed5fa8e1b174ff1176899b76d08003148445bdc6f68f3c7f59f8c6729e841'
    import PIL.Image
    assert PIL.Image.open(pic).size==(2806,3797)
    assert PIL.Image.open(paths['native']).size==(2691,3770)
    d=json.loads(Path('positions.json').read_text())
    result={}
    for v in editions[:-1]:
        key=v+'/split/later';rec={}
        _,eligible=events(v,False,True)
        for first,para in product((True,False),repeat=2):
            k=('par'if para else 'line')+('Start'if first else 'End')
            for length in [False,True]:
                x=estimate(eligible,first,para,length)
                if x is None:assert d[key][k] is None;continue
                assert x['actual']==d[key][k]['observed']
                if v in ('ZL','IT'):print(v,k,length,x['variable'],x['actual'],round(x['expected'],3),round(x['conditionalTail']['ge'],4),round(x['conditionalTail']['le'],4))
                rec[k+('/edge_and_size'if length else '/edge')]=x
        result[key]=rec
    store("matched.json",result)
if __name__=='__main__':main()

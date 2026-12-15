"""Overgenerous eligibility across readings. No probabilistic combination of related editions."""
from trial import *
def inspect(f,v):
    pp=paragraphs(f,v,False)
    rr=rows(f,v)
    ok=[]
    for p in pp:
        rows1=[s for i,s,a in rr if p['start']<=i<=p['stop']]
        options1=[options(b)for s in rows1 for b in blocks(s)]
        possible={t for groups in options1 for option in groups for t in option}
        wild=any(not pure(t)for t in possible)
        a={k:any(pure(t)and pred(t)[k]for t in possible)for k in ('A','A0')}
        a['unknown']=wild;a['start']=p['start']
        # Only the first four slots are used. Keep column counts, not an early commitment to one comma setting.
        d={0};okslots=set();pref=set();substr=set();unsure=set()
        for choices in options1:
            nxt=set()
            for item in choices:
                for consumed in d:
                    for j,t in enumerate(item,consumed+1):
                        if j>4:break
                        if not pure(t):unsure.add(j)
                        else:
                            if t=='ok':okslots.add(j)
                            if t.startswith('ok'):pref.add(j)
                            if 'ok'in t:substr.add(j)
                    nxt.add(min(4,consumed+len(item)))
            d=nxt
            if d=={4}: break
        a.update(word=sorted(okslots),prefix=sorted(pref),inside=sorted(substr),wild=sorted(unsure))
        ok.append(a)
    return ok
def bound(mask,s):
    assert set(s)=={'H','S'}
    n=len(mask);traces=Counter();best=None;witness=None;always=None
    for seq in combinations(range(len(s)),n):
        fail={i+1 for i,k in enumerate(seq)if s[k]=='H'and not mask[i]}
        count=len(fail);traces[count]+=1
        always=fail if always is None else always & fail
        if best is None or count<best:
            best=count
            witness=dict(choice=[i+1 for i in seq],failed=sorted(fail))
    lower=max(0,n-s.count('S')-sum(mask))
    assert lower<=best
    return dict(possible=sum(mask),ineligible=[i+1 for i,t in enumerate(mask)if not t],
        minimumPale=max(0,n-s.count('S')),nPar=n,unorderedFloor=lower,orderedMin=best,
        distribution=traces,witness=witness,alwaysMiss=sorted(always))
def audit(f,stars):
    stuff={v:inspect(f,v)for v in trans}
    assert len({tuple(a['start']for a in vv)for vv in stuff.values()})==1
    row=list(zip(*stuff.values()))
    def report(samples):
        out={}
        for k in ('A','A0'):
            mask=[any(a[k]or a['unknown'] for a in r)for r in samples]
            out[k]=bound(mask,stars)
        for slot in ({3},{4},{3,4}):
            name="slot"+''.join(str(i)for i in sorted(slot))
            out[name]={m:[i for i,r in enumerate(samples,1)if any(set(a[m])&slot for a in r)]
                      for m in ('word','prefix','inside','wild')}
            out[name]['insideOrUnknown']=sorted(set(out[name]['inside']+out[name]['wild']))
        return out
    return dict(input=stuff,anyEdition=report(row),individual={v:report([(a,)for a in q])for v,q in stuff.items()})
def main():
    verify()
    ss=consensus()['both'];out={}
    for f in ('f103r','f104r'):
        result=audit(f,ss[f]);out[f]=result
        print(f,result['anyEdition'])
    assert bound([False,False,True],'HSSH')['orderedMin']==0
    assert bound([False,False,False],'HSSH')['orderedMin']==1
    assert bound([True,False,False],'SHH')['orderedMin']==2
    store('extra.json',out)
if __name__=='__main__':main()

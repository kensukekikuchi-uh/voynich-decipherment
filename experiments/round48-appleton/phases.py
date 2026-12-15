"""Appleton B.1, B.3 and B.4: direct token tests, no semantic or laboratory interpretation."""
from common import *
def evidence():
    d=json.loads(paths['yale'].read_text())
    canvases=[(k+1,x['label']['none'][0],x['id'])for k,x in enumerate(d['items'])]
    c=[(n,s,q)for n,s,q in canvases if s in {'11v','12r','12v','13r','2r'}]
    assert len(c)==3 and c[1][0]+1==c[2][0]
    assert [s for n,s,q in c]==['2r','11v','13r']
    return c
def phases(w):
    k=tuple(cls.get(t,0)for t in w);shown=tuple(x for x in k if x)
    uniq=sorted(set(shown));full=(len(uniq)==7)
    correct=maxsubseq(shown,range(1,8))
    count=None
    if full:
        # Keeping repeated labels makes several valid orders possible.
        count=sum(maxsubseq(shown,p)==7 for p in permutations(range(1,8)))
    return dict(occurrences=len(shown),phaseIDs=uniq,bestPrefix=correct,all7=full,ordered=correct==7,
            strict=contains(k,range(1,8)),attainableOrders=count)
def perframe(rr,join):
    w=tuple(chain.from_iterable(r.words(join)for r in rr))
    blocks=tuple(chain.from_iterable(r.blocks()for r in rr))
    q=dict(allFive=set(seq)<=set(w),prefix=maxsubseq(w,seq),
          withinRecord=[r.loc for r in rr if contains(r.words(join),seq)],
          withinPiece=[r.loc for r in rr if any(contains(s,seq)for s in r.zones(join))],
          wholeRow=[r.loc for r in rr if r.words(join)==seq],
          acrossRows=contains(w,seq),unspacedRaw=''.join(seq) in ''.join(w),
          anyCommaPrefix=bestprefix(blocks,seq,False),wildPrefix=bestprefix(blocks,seq,True))
    p=phases(w)
    p['anyCommaPrefix']=bestprefix(blocks,range(1,8),False,True)
    p['wildPrefix']=bestprefix(blocks,range(1,8),True,True)
    return dict(worked=q,canonical=p)
def profile(rr):
    worked=[x['worked']for x in rr.values()]
    canonical=[x['canonical']for x in rr.values()]
    def select(which,pred,field):
        return [name for name,x in rr.items() if pred(x[which][field])]
    def exact(k):return lambda t:t==k
    q={field:select('worked',bool,field)for field in ('allFive','withinRecord','withinPiece','wholeRow','acrossRows','unspacedRaw')}
    p={field:select('canonical',bool,field)for field in ('all7','ordered','strict')}
    for f in ('prefix','anyCommaPrefix','wildPrefix'):
        q[f]=select('worked',exact(5),f)
        q[f+'Distribution']=Counter(str(x[f])for x in worked)
    for f in ('anyCommaPrefix','wildPrefix'):
        p[f]=select('canonical',exact(7),f)
    p.update(bestPrefix=Counter(str(x['bestPrefix'])for x in canonical),
             diversity=Counter(str(len(x['phaseIDs']))for x in canonical),
             individualPresence=Counter(str(id)for x in canonical for id in x['phaseIDs']),
             attainableOrders={name:s['canonical']['attainableOrders'] for name,s in rr.items() if s['canonical']['all7']})
    return dict(denominator=len(rr),worked=q,canonical=p)
def edition(v,join):
    ref=positions(v,join)
    if v=='LSI':
        # No adjacency across distinct witnesses or incomplete interlinear excerpts.
        ref['anySingleRecord']=[r.loc for r in records(v)if contains(r.words(join),seq)]
        ref['anySingleExact']=[r.loc for r in records(v)if r.words(join)==seq]
        ref['anySingleOrdered']=[r.loc for r in records(v)if maxsubseq(r.words(join),seq)==5]
        return ref
    data={f:perframe(rr,join)for (f,tr),rr in frames(v).items()}
    ref['full']=profile(data)
    ref['later']=profile({f:x for f,x in data.items()if re.match(r'f\d+',f)and int(re.match(r'f(\d+)',f)[1])>16})
    ref['f2r']=data['f2r']
    return ref
def targets(v):
    clean=[r for r in records(v)if r.face=='f2r'and r.number=='4']
    assert clean and all(r.words()[-1]=='d' for r in clean)
    real=[r for r in clean if r.words()[0]=='shaiidy']
    # The old interlinear is the explicit photo-to-text check for both edges.
    if v=='LSI':assert real
    for r in clean:
        planted=Row(r.v,r.panel,r.face,r.number,r.kind,r.transcriber,r.begin,r.end,'.'.join(seq))
        assert f2r(planted,False)['same']
        assert perframe([planted],False)['worked']['withinPiece']==[r.loc]
        assert maxsubseq(planted.words(),seq[::-1])<5
    return dict(positiveLastD=[r.loc for r in clean],positiveBoth=[r.loc for r in real],syntheticReplacementRows=len(clean))
def checks():
    import random
    rng=random.Random(4800)
    trials=0
    for _ in range(160):
        blocks=tuple(tuple(rng.choice(['aa','ab','c','?'])for _ in range(rng.randrange(1,4))) for _ in range(rng.randrange(1,5)))
        for wild in (0,1):
            pat=('aa','ab','c')
            def direct(data):
                z=0
                for s in data:
                    if z<len(pat)and(s==pat[z]or(wild and '?' in s)):z+=1
                return z
            expected=max(direct(chain.from_iterable(d))for d in product(*(options(b)for b in blocks)))
            assert bestprefix(blocks,pat,wild)==expected
            trials+=1
    cycle=tuple(next(s for s,c in cls.items()if c==p)for p in range(1,8))
    cp=phases(cycle);cm=phases(cycle[::-1])
    assert cp['ordered'] and cp['strict'] and cp['attainableOrders']==1 and cm['all7']and not cm['ordered']
    return dict(subsequenceTests=trials,cycle=cycle,cycleCheck=cp,reversed=cm,locationControls={v:targets(v)for v in editions})
def main():
    verify()
    result=dict(yale=evidence(),sourceLabels=labels,sourcePhases=cls,sequence=seq,
        counts={v:counts(v)for v in editions},controls=checks())
    for v in editions:
        print(v,result['counts'][v]['split']['groups'],result['counts'][v]['split']['plainLetters'])
        for j in (False,True):
            out=edition(v,j)
            result[v+('/join' if j else '/split')]=out
            print('join' if j else 'split',*[out[k]for k in ('attestedFace','lineHits','allHits','frequencyEqualsNumber','possibleRaw')],end='; ')
            if v=='LSI':print('in one row:',len(out['anySingleOrdered']));continue
            q=out['full']['worked'];p=out['full']['canonical']
            print('worked #candidates any/ord/wild/adj',*[len(q[k])for k in ['allFive','prefix','wildPrefix','acrossRows']], '7 phases any/ord/adj:',*[len(p[k])for k in ['all7','ordered','strict']])
    store('phases.json',result)
if __name__=='__main__':main()

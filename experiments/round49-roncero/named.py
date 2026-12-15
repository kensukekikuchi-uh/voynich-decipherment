"""Source-location checks, full enumeration of monotone star/paragraph injections."""
from trial import *
from math import comb
def scaled(f,pp):
    rows=heights[f]
    z={i:None if y is None else int(round(1000*y))for i,y,*rest in rows}
    assert set(z)==set(range(1,len(rows)+1))
    blank=[i for i,x in z.items()if x==None]
    for i in blank:
        assert i-1 not in blank and i+1 not in blank
        z[i]=Q(z[i-1]+z[i+1],2)
    dy=Q(median([Q(z[i]-z[i-1]) for i in range(2,len(rows)+1)]))
    assert dy>0
    sy=[y*1000 for y in starY[f]]
    py=[z[p['start']]for p in pp]
    return sy,py,dy,blank
def grid(f,pp):
    sy,py,dy,blank=scaled(f,pp)
    assert len(py)<=len(sy)
    # Distances in doubled 1/1000px of R3's reduced margin sheet (header cancels).
    d=[[int(2*abs(y-t))for t in sy]for y in py]
    allout=[];close=[];minset=[];best=None
    for choice in combinations(range(len(sy)),len(py)):
        v=[r[j]for r,j in zip(d,choice)]
        allout.append(choice)
        if max(v)<=3*dy:close.append(choice)
        u=sum(v)
        if best==None or u<best:best=u;minset=[choice]
        elif u==best:minset.append(choice)
    assert len(allout)==comb(len(sy),len(py))
    return dict(stars=len(sy),paragraphs=len(py),startRows=[p['start']for p in pp],
               starY=starY[f],paragraphY=[float(v)/1000 for v in py],spacing=float(dy)/1000,interpolated=blank,
               minSum=float(best)/(2*float(dy)),nearCount=len(close),smallestCount=len(minset),
               nearest=[[i+1 for i in p]for p in minset]),dict(full=allout,near=close,minsum=minset)
def projection(pp,stars,family):
    return [''.join(stars[i]for i in choice)for choice in family]
def bounds(scores):
    absent=scores.count(None)
    y=[v for v in scores if v is not None]
    if not y:return dict(eligible=0,unavailable=absent)
    return dict(eligible=len(y),unavailable=absent,positive=sum(x>0 for x in y),zero=y.count(0),
                   low=report(min(y)),high=report(max(y)))
def case(pp,arr,family,detail=False):
    seqs=projection(pp,arr,family)
    a=dict(alignments=len(seqs),distinctProfiles=len(set(seqs)),scores={})
    if not seqs:return a
    for k in codes:
        v=values(pp,k);u=values(pp,k,True)
        # Repeated profiles from different omissions count as different injections.
        rows={}
        for s in set(seqs):
            rows[s]=(contrast(s,v,direction(k)),contrast(s,u,direction(k)))
        y=[rows[s][0]for s in seqs];p=[rows[s][1]for s in seqs]
        r=dict(density=bounds(y),presence=bounds(p))
        if r['density']['eligible']:
            for j,fn in [('lowest',min),('highest',max)]:
                idx=y.index(fn(v for v in y if v is not None))
                r[j]=dict(choice=[b+1 for b in family[idx]],profile=seqs[idx])
        if detail:
            r['examples']=[dict(profile=s,rate=report(rows[s][0]),presence=report(rows[s][1]),byLabel=displays(s,pp,k))for s in seqs[:3]]
        a['scores'][k]=r
    return a
def locator(f,v,j,arr):
    pp=paragraphs(f,v,j)
    spec,family=grid(f,pp)
    obs=dict(missing=sum(p['missing'] for p in pp),n=sum(p['n']for p in pp),nPara=len(pp),
             counts={k:sum(p['counts'][k] for p in pp)for k in codes},
             nWith={k:sum(p['counts'][k]>0 for p in pp)for k in codes},
             nWithBoth=sum(p['counts']['A']>0 and p['counts']['B']>0 for p in pp))
    d=dict(observations=obs,geometry=spec,labels=arr)
    for k,x in family.items():d[k]=case(pp,arr,x,detail=k=='minsum')
    return d
def main():
    verify();cc=consensus();result={}
    for f in ('f103r','f104r','f108v'):
        result[f]={}
        for v,j in product(trans,(False,True)):
            g=key(v,j)
            x=locator(f,v,j,cc['both'][f])
            result[f][g]=x
            if v=='ZL'and not j:
                for opt in ('Ronly','readerS','readerG'):
                    result[f][opt]=locator(f,v,j,cc[opt][f])
                # Sensitivity to unresolved stars for the source pairing.
                for a,xx in candidates([cc['both'][f]]):
                    if a:result[f]['completion_'+a]=locator(f,v,j,xx[0])
            if v=='RF'or j:continue
            print(f,g,x['observations'],x['geometry']['nearCount'],x['geometry']['smallestCount'])
            for t in ('A','A0','B'):
                row=[]
                for k in ('full','near','minsum'):
                    r=x[k]
                    if not r['alignments']:row.append('—');continue
                    q=r['scores'][t]['density']
                    row.append((q.get('positive'),q['eligible'],*[round(q[b]['decimal'],5)for b in ('low','high')if b in q]))
                print(t,row)
    store('named.json',result)
if __name__=='__main__':main()

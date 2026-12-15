#!/usr/bin/env python3
"""Do physically aligned text resumption points after an illustration and the
start of the whole row show the same avoidance? Same pairs of manuscript lines.
Rows' left and right openers always move together under the null shuffle."""
from geometry_switch import *
def paired(src,V,boxes,paragraph=False,B=4999,min_words=1):
    ls=align(src);starts=[];block=co.defaultdict(list)
    section=0
    for h,l in enumerate(ls):
        if h==0 or not cross(ls[h-1],l):section+=1
        if l.par or l.seps.count('|')!=1:continue
        j=l.seps.index('|')+1
        if not l.words[0] or not l.words[j] or min(j,len(l.words)-j)<min_words:continue
        b=V.get((l.page,l.no))
        x=[None,None]
        if b is not None:
            seq=difflib.SequenceMatcher(a=l.words,b=b.words,autojunk=False)
            mp={i+r:k+r for i,k,n in seq.get_matching_blocks() for r in range(n)}
            x=[boxes.get((l.page,l.no,mp.get(ii))) for ii in (0,j)]
        key=(l.page,l.hand,section if paragraph else l.end)
        block[key].append(len(starts))
        starts.append((l,l.words[0][0],l.words[j][0],x))
    pairs=[];dx=[];f=[]
    for k,(a,b) in enumerate(zip(starts,starts[1:])):
        if not cross(a[0],b[0]):continue
        pairs.append((k,k+1));f.append(a[0].folio)
        dx.append([abs(i[0]-j[0]) if i and j and 0<j[1]-i[1]<12 else np.inf for i,j in zip(a[3],b[3])])
    dx=np.asarray(dx);f=np.array(f)
    pos=np.tile(np.arange(len(starts),dtype='int32'),(B+1,1))
    rng=np.random.default_rng(448651)
    for ids in block.values():
        if len(ids)>1:pos[1:,ids]=rng.permuted(pos[1:,ids],axis=1)
    links=np.asarray(pairs);L,R=np.array([[ord(a),ord(b)] for _,a,b,_ in starts],dtype='int16').T
    u,v=pos[:,links[:,0]],pos[:,links[:,1]]
    left=L[u]==L[v];resumed=R[u]==R[v]
    out={}
    for name,mask in [('all',f>0),('aligned_both',np.max(dx,axis=1)<=1.0),('mapped_both',np.isfinite(dx).all(1))]:
        m=left[:,mask].mean(1);n=resumed[:,mask].mean(1)
        col=(left[:,mask].astype(float)-resumed[:,mask])
        dif=col[0]-col[1:].mean(0);fol=f[mask]
        by=[[sum(dif[fol==j]),(fol==j).sum()] for j in np.unique(fol)]
        out[name]=dict(n=int(mask.sum()),leaves=len(by),left_repeat=int(left[0,mask].sum()),
                       right_repeat=int(resumed[0,mask].sum()),left=summary(m),right=summary(n),
                       paired=summary(m-n),delta=round(float(dif.mean()),6),
                       CI_leaf=boot(by,rng),permutations=B)
    return out
def main():
    v=align('VT');boxes=locs(v);V={(l.page,l.no):l for l in v}
    out={}
    for tag in ['ZL','IT','RF']:
        for p,minimum in [(False,1),(True,1),(False,2)]:
            res=paired(tag,V,boxes,p,min_words=minimum)
            out[tag+('_paragraph' if p else '_page_end')+('_2plus' if minimum==2 else '')]=res
            for typ,q in res.items():
                print(tag,p,typ,q['n'],q['left_repeat'],q['left']['mu'],q['right_repeat'],q['right']['mu'],q['delta'],q['CI_leaf'],q['paired']['p2'])
    (HERE/'drawing_starts.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()

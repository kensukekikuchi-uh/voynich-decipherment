"""Sensitivity to one lost partial codeword per edge for depth-two dictionaries.
The C++ prescreen only uses a necessary lower bound. Here verify winners and their
maximum number of completely visible doublets. Ignore all cross-edge cost, so any
exclusion is conservative even with no knowledge of flanking symbols.
"""
from image_units import *
ALL=SRC+'CQS'
def trim(s,heads,j):
    a=[]
    while j<len(s):
        k=j+1+(s[j] in heads)
        if k>len(s):break
        a.append(s[j:k]);j=k
    return tuple(a)
def common(rows,heads):
    must=set()
    for r in rows:must.update(set(trim(r.raw,heads,0))&set(trim(r.raw,heads,1)))
    return must
def cover(rows,table,heads):
    two=[];starts=0;ends=0
    for r in rows:
        candidates=[]
        for j in (0,1):
            u=trim(r.raw,heads,j)
            if set(u)<=table:
                lost=len(r.raw)-j-sum(map(len,u))
                assert lost in (0,1)
                candidates.append((sum(len(x)==2 for x in u),-j,-lost))
        if not candidates:return None
        n,a,b=max(candidates)
        two.append(n);starts-=a;ends-=b
    return dict(max_fully_visible_doublets=sum(two),example_missing_starts=starts,example_missing_ends=ends,
            complete_doublet_coverage=2*sum(two)/sum(len(r.raw)for r in rows))
def screen(rows,n,k):
    source='\n'.join(r.raw for r in rows)+'\n'
    t=subprocess.check_output([str(HOME/'clip'),str(n),str(k)],input=source.encode('ascii')).decode()
    return {''.join(c for i,c in enumerate(ALL[:n])if int(a)>>i&1):int(b)for a,b in (s.split()for s in t.splitlines())}
def check(rows):
    # Check all masks on many tiny inputs by a second implementation.
    rng=random.Random(89455)
    for _ in range(50):
        n=rng.randrange(1,7);k=rng.randrange(1,8)
        rr=[replace(rows[0],raw=''.join(rng.choices(ALL[:n],k=rng.randrange(1,25))))for _ in range(rng.randrange(1,15))]
        true={}
        for mask in range(1<<n):
            h=''.join(c for i,c in enumerate(ALL[:n])if mask>>i&1)
            count=len(common(rr,h))
            if count<=k:true[h]=count
        assert true==screen(rr,n,k)
def run(rows,n):
    screen_result=screen(rows,n,23);out=[]
    for heads,count in screen_result.items():
        need=common(rows,heads)
        assert len(need)==count
        # For these particular survivors the bound alone supplies a sufficient
        # witness. If there were slack and no cover we would not claim exclusion.
        sufficient=cover(rows,need,heads)
        assert sufficient is not None
        assert not heads or count==23 # no other active head leaves possible
        out.append(dict(heads=heads,necessary=sorted(need),leaf_count=count,**sufficient))
    return dict(masks=1<<n,lines=len(rows),units=sum(len(r.raw)for r in rows),survivors=out)
if __name__=='__main__':
    rows=take();check(rows)
    out={'raw':run(rows,19),'strict_p0':run(modes(rows)['strict_p0'],22)}
    print({key:[(s['heads'],s['max_fully_visible_doublets'])for s in d['survivors']]for key,d in out.items()})
    write(HOME/'clip.json',out)

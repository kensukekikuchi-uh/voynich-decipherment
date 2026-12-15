"""No source reprint: sparse, manually checked vocabulary positions, print n9."""
from latin import *
from fetch_inputs import items
def inspect():
    for name,url,expected in list(items(True))[-4:]:
        if (D/name).exists():assert hashlib.sha256((D/name).read_bytes()).hexdigest()==expected
    lengths=[23,10,13,9]
    # First 3 sentences. Break at printed colon after creauit. Omit marginal heading.
    locations={(1,5):'in',(3,7):'in',(3,11):'et'}
    rows=[(1,'n9:'+str(i),tuple(locations.get((i,j),'#')for j in range(1,n+1)))for i,n in enumerate(lengths,1)]
    g=articles()
    assert all('#'not in w for r in g.values()for _,_,w in r)
    out={}
    for n in (1,2,3,5):
        ref=counts(rows,n)
        out[n]=dict(sample_windows=sum(ref.values()),by_arm={k:match(counts(a,n),ref)for k,a in g.items()})
    return dict(printed_sample_tokens=sum(lengths),alignment=out)
if __name__=='__main__':print(json.dumps(inspect(),indent=2))


"""Same codec, but exact markers are intentionally planted, so the true answer is known."""
from evaluate import *
def plant(lines,witness):
    out=[]
    for l in lines:
        w=list(l.words)
        for j,(u,v) in enumerate(zip(l.words,l.words[1:]),start=1):
            if not u or not v or l.marks[j-1]!='.':continue
            base=v if witness else decode(v)[0]
            bit=int((u[-1]=='y')^(base[1:2]=='a'))if base.startswith('o')else None
            t=encode(base,bit);assert decode(t)==(base,bit)
            w[j]=t
        out.append(replace(l,words=tuple(w)))
    return out
def known(source,is_german):
    l=plant(source,is_german)
    events,_=entries(l);m=keys(events)
    for r in events:assert r.bit==int((r.a=='y')^(r.x=='a'))
    q=evaluate(l,m,varieties('ZL'))
    for z in ('primary','internal'):
        v=q[z]['combined']
        assert not v['errors'] and v['covered']>0 and v['true_positive']>0
    return dict(model=m,results=q)
if __name__=='__main__':
    model()
    assert sha((SRC_DIR/'plant.py').read_bytes())=='3297b6d6289b3edbec9f99107aa4d653b224a2747c609ecea721a682ce9acd32'
    from plant import frames
    l=read('ZL');d={'ZL_mask':known(l,False),'ReF':known(frames(l),True)}
    for k,r in d.items():compact(k,r['results'])
    put(d,'positive.json')

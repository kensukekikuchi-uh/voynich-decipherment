"""Evaluate a frozen exact rule and its reversible exception-preserving transform."""
from frozen import *
def quotient(x,y):return None if not y else round(x/y,7)
def model():
    assert sha((D/'model.json').read_bytes())=='bb86e4128ad62d52e70a60dc3409dbf7e8a7f9e6fb2f7a0384d925edeb4170ca'
    assert sha((D/'PLAN.txt').read_bytes())=='0f202021bdf134e1a5a421ba93fd54852a91548c84c35d93c6fa22798506d305'
    m=json.loads((D/'model.json').read_text());assert freeze()==m
    return m['models']
def varieties(src):
    f,checksum=SRC[src];data=(ROOT/f).read_bytes();assert sha(data)==checksum
    out={}
    for h in data.decode('latin1').splitlines():
        match=re.match(r'^<([^,.>]+)>',h)
        if match:
            props=dict(re.findall(r'\$(\w)=([^ >]+)',h));out[match[1]]=props.get('L','?')
    return out
def oracle(events):
    n=defaultdict(Counter)
    for r in events:n[r.a+r.x][r.bit]+=1
    allow={key:ct[1]for key,ct in sorted(n.items())if not ct[0]}
    total=sum(r.bit for r in events)
    conflicts=sum(1 for ct in n.values()if ct[0]and ct[1])
    return dict(n=len(events),ones=total,max_markers=sum(allow.values()),max_share=quotient(sum(allow.values()),total),
             mixed_cells=conflicts,all_cells=len(n),ones_only=allow,
             irreducible_error_if_every_slot_decoded=sum(min(ct[0],ct[1])for ct in n.values()))
def act(model,r):
    cell=model['cells'].get(r.a+r.x)
    return None if cell is None else cell['pred']
def trans(lines,mdl):
    # Involutive codec at exact marker slots, no silent error correction.
    out=[]
    for l in lines:
        new=list(l.words)
        for j,(u,v) in enumerate(zip(l.words,l.words[1:]),start=1):
            if not u or not v or l.marks[j-1]!='.':continue
            base,q=decode(v)
            if q is None:continue
            key=u[-1]+(base[1:2]or '#')
            guess=mdl['cells'].get(key,{}).get('pred',0)
            new[j]=encode(base,q^guess)
            assert new[j][-1]==v[-1]
        out.append(replace(l,words=tuple(new)))
    return out
def stats(events,mdl):
    hits=Counter();covered=Counter();errors=[]
    for r in events:
        shot=act(mdl,r)
        if shot is not None:
            covered[r.a+r.x]+=1
            if shot!=r.bit:errors.append([r.page,r.no,r.j,r.a+r.x,shot,r.bit])
        hits[(shot,r.bit)]+=1
    tp=hits[1,1];fp=hits[1,0];fn=hits[0,1];tn=hits[0,0]
    yes=tp+fn+hits[None,1];n=tp+fp+fn+tn
    return dict(eligible=len(events),ones=yes,covered=n,share_covered=quotient(n,len(events)),covered_by_cell=covered,
         true_positive=tp,false_positive=fp,true_negative=tn,false_negative=fn,errors=fp+fn,error_share=quotient(fp+fn,n),
         abstain_1=hits[None,1],abstain_0=hits[None,0],removed_q_share=quotient(tp,yes),net_shortening=tp-fp,
         remaining_markers=yes-tp+fp,error_positions=errors,oracle=oracle(events))
def evaluate(lines,models,var):
    events,mask=entries(lines)
    out={}
    for variant,mdl in models.items():
        keep=lambda r:r.block!='O'if variant=='primary'else(r.block=='O'and inner(r.sheet))
        test=[r for r in events if keep(r)]
        train_sheets=set(mdl['sheets']);assert not train_sheets&{r.sheet for r in test}
        testlines=[r for r in lines if keep(r)]
        t=trans(testlines,mdl);assert trans(t,mdl)==testlines
        n,_=entries(t);assert len(n)==len(test)
        assert all(replace(s,bit=u.bit)==u for s,u in zip(n,test))
        q=stats(test,mdl)
        assert q['remaining_markers']==sum(r.bit for r in n)
        assert q['net_shortening']==sum(len(s)for r in testlines for s in r.words)-sum(len(s)for r in t for s in r.words)
        fn=(lambda r:r.block)if variant=='primary'else(lambda r:var[r.page])
        parts={v:stats([r for r in test if fn(r)==v],mdl)for v in sorted(set(map(fn,test)))}
        out[variant]=dict(combined=q,parts=parts,roundtrip_lines=len(t),tested_sheets=sorted({r.sheet for r in test}))
    out['oracle_all']=oracle(events)
    return out
def compact(k,r):
    print(k,'Oracle',r['oracle_all']['max_markers'],r['oracle_all']['ones'])
    for x in ('primary','internal'):
        for g,y in r[x]['parts'].items():
            print(x,g,[(k,y[k])for k in ('eligible','ones','covered','errors','true_positive','net_shortening')],y['oracle']['max_markers'])
if __name__=='__main__':
    m=model();out={}
    for k in SRC:
        out[k]=evaluate(read(k),m,varieties(k));compact(k,out[k])
    put(out,'observed.json')

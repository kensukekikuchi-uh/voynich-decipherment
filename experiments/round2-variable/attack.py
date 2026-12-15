"""Blind prefix-free attack with paired controls. No known key enters training."""
from base import *
from functools import lru_cache
@lru_cache(None)
def control_text(lang):
    if lang=='la':
        p=HOME.parent/'cipher_periodic'/'aeneid.xml'
        if not p.exists():p=HOME.parent/'polytest'/'aeneid.xml'
        assert sha(p)=='91a1882ad5c348c86120f5af374d38f2e35a18c044e077323ebb5aaa885dd09b'
        return norm(''.join(''.join(x.itertext()) for x in ET.parse(p).findall('.//{*}l')))
    return norm(Path('input/examples/divina_commedia.txt').read_text())
def hidden_book(shape):
    # Code shape 1 uses the only viable double-leading head seen in the pooled structural diagnostic.
    # Shape 2 demonstrates recovery of another, more spread inventory. Neither supplied to the solver.
    multi={1:['ch','ck','ct','cp','cf'],2:['qo','qa','qe','ch','ck','in','ir']}[shape]
    active=set(s[0]for s in multi)
    leaves=sorted([s for s in SRC if s not in active]+multi)
    assert len(leaves)==23
    source=list(ALPH);random.Random(746612+273*shape).shuffle(source)
    return dict(zip(source,leaves))
def encrypt(rows,l,shape):
    table=hidden_book(shape);txt=control_text(l);p=0;out=[];skips=0
    for r in rows:
        # Find the next nonoverlapping text segment of exactly the required raw width.
        while True:
            n=0;gold=[];j=p
            while n<len(r.raw):
                code=table[txt[j]];gold.append((code,txt[j]));n+=len(code);j+=1
            if n==len(r.raw):break
            p+=1;skips+=1
        p=j;raw=''.join(k for k,v in gold);cell=replace(r,raw=raw,gold=tuple(gold))
        assert len(raw)==len(r.raw) and len(cell.render())==len(r.render())
        assert parse(raw,set(k[0]for k in table.values()if len(k)==2))==tuple(k for k,v in gold)
        out.append(cell)
    assert metadata(rows)==metadata(out)
    return out,dict(skipped_source_chars=skips,table=table,used_chars=sum(len(r.gold)for r in out))
def negative(rows,shape):
    rng=random.Random(643716+shape)
    out=[]
    for r in rows:
        buckets=C.defaultdict(list)
        for k,c in r.gold:buckets[len(k)].append((k,c))
        for v in buckets.values():rng.shuffle(v)
        g=[buckets[len(k)].pop()for k,c in r.gold]
        assert C.Counter(g)==C.Counter(r.gold)
        out.append(replace(r,gold=tuple(g),raw=''.join(k for k,v in g)))
    assert metadata(rows)==metadata(out)
    return out
def weighted_initial(texts,model):
    # Use available short contexts at line starts as well. Never bridge across lines.
    cost=0.;n=0
    for text in texts:
        letters=[ALPH.index(a)for a in text]
        for j in range(len(letters)):
            h=min(j+1,len(model));cost-=float(model[h-1][tuple(letters[j-h+1:j+1])]);n+=1
    return cost,n
def known(rows,book,fn):
    valid=[];bad=[]
    for r in rows:
        code=fn(r.raw)
        if code is None or any(x not in book for x in code):
            bad.append(r);continue
        y=''.join(book[k] for k in code)
        rev={v:k for k,v in book.items()}
        assert len(rev)==len(book)
        assert ''.join(rev[c] for c in y)==r.raw
        valid.append((r,code,y))
    return valid,bad
def loss(rows,book,fn,model):
    good,bad=known(rows,book,fn)
    b,n=weighted_initial([a[-1]for a in good],model)
    raw=sum(len(r.raw)for r,_,_ in good)
    return dict(lines=len(rows),invalid_lines=len(bad),unknown_raw=sum(len(r.raw)for r in bad),
                scored_raw=raw,letter_count=n,bits_per_raw=b/raw if raw else None,bits_per_decoded=b/n if n else None)
def fit_candidate(train,val,fn,model,active):
    seq=[fn(r.raw)for r in train];assert all(seq)
    units=sorted(set(itertools.chain.from_iterable(seq)))
    assert len(units)<=A
    codeid={w:ALPH[i]for i,w in enumerate(units)}
    texts=[''.join(codeid[u]for u in row)for row in seq]
    sols=sorted(solve(nt(None,texts),model,87644,10),reverse=True)
    a,b=sols[0];book=dict(zip(units,b))
    keys=[dict(zip(units,k))for _,k in sols]
    return dict(active=active,learned_book=book,keys=keys,train_score=a,validation=loss(val,book,fn,model))
def rank(x):
    v=x['validation']
    return (v['unknown_raw'],v['bits_per_raw']if v['bits_per_raw'] is not None else float('inf'),str(x['active']))
def accuracy(rows,book,fn):
    good,bad=known(rows,book,fn)
    def positioned(pairs):
        a=0;ans={}
        for u,x in pairs:
            ans[a,a+len(u)]=x;a+=len(u)
        return ans
    total=sum(len(x.gold)for x in rows);same=0;right=0
    for r,code,y in good:
        gold=positioned(r.gold);pred=positioned(zip(code,y))
        same+=sum(k in pred for k in gold)
        right+=sum(pred.get(k)==v for k,v in gold.items())
    return dict(gold_letters=total,aligned_boundaries=same,correct_letters=right,accuracy=right/total,segmentation_recall=same/total)
def order(rows,book,fn,model,reps=499):
    # Permute complete codewords only inside each line and only across equal widths.
    # Every raw length, all punctuation positions, both ornaments, codeword geometry and
    # the multiset of symbols per line remain unchanged; unknown lines are never bridged.
    groups=C.defaultdict(list);chars=[];quads=[]
    for i,(r,code,y) in enumerate(known(rows,book,fn)[0]):
        for j,u in enumerate(code):
            groups[i,len(u)].append(len(chars));chars.append(ALPH.index(y[j]))
            if j>=3:quads.append(len(chars)-1)
    if not quads:return {}
    q=np.asarray(quads);seq=np.array(chars);n=len(seq)
    def score(z):return float(-model[3][z[q-3],z[q-2],z[q-1],z[q]].mean())
    rng=np.random.default_rng(441075)
    orig=score(seq);cost=[];moved=[]
    concat=np.array(list(itertools.chain.from_iterable(groups.values())))
    base=np.repeat(np.arange(len(groups)),[len(v)for v in groups.values()]);inv=np.argsort(concat)
    for rep in range(reps):
        ix=concat[np.argsort(base+rng.random(n))[inv]]
        z=seq[ix];cost.append(score(z));moved.append(float((z!=seq).mean()))
    return dict(contexts=len(q),orig=orig,shuffled=mean(cost),gain=mean(cost)-orig,
                p=(1+sum(c<=orig for c in cost))/(reps+1),moved=mean(moved),reps=reps)
def boundary_order(rows,book,fn,model,reps=499):
    # Independent supplementary test across surviving certain dots.
    # Cuts through a codeword are not forced. Permute whole blocks by decoded width, page,
    # literal first and last raw character. Each scored target is the first character after a dot.
    groups=C.defaultdict(list);chars=[];chunks=[];targets=[];indices=[];offsets=[]
    for r,code,y in known(rows,book,fn)[0]:
        boundaries={n for n,v in r.marks if v=='.'}
        cursor=0;starts=[]
        for i,w in enumerate(code):
            if i==0 or cursor in boundaries:starts.append(i)
            cursor+=len(w)
        starts.append(len(code))
        for a,b in zip(starts,starts[1:]):
            word=''.join(code[a:b]);sid=len(chunks);chunks.append(y[a:b])
            groups[r.page,b-a,word[0],word[-1]].append(sid)
            if a>=3:targets.append(len(chars))
            for j,c in enumerate(y[a:b]):indices.append(sid);offsets.append(j);chars.append(ALPH.index(c))
    if not targets:return {}
    w=max(map(len,chunks));z=np.zeros((len(chunks),w),np.int32)
    z[indices,offsets]=chars;idx=np.asarray(indices);off=np.asarray(offsets)
    target=np.asarray(targets)[None,:]-np.arange(3,-1,-1)[:,None]
    ii=idx[target];oo=off[target]
    def val(p):return z[p[ii],oo]
    def cost(t):a,b,c,d=t;return float(-model[3][a,b,c,d].mean())
    n=len(chunks);u=val(np.arange(n));orig=cost(u);scores=[];changed=[]
    rng=np.random.default_rng(60872)
    concat=np.array(list(itertools.chain.from_iterable(groups.values())))
    base=np.repeat(np.arange(len(groups)),[len(v)for v in groups.values()]);inv=np.argsort(concat)
    for _ in range(reps):
        ix=concat[np.argsort(base+rng.random(n))[inv]];x=val(ix)
        scores.append(cost(x));changed.append(float(np.mean(np.any(x!=u,axis=0))))
    return dict(contexts=len(targets),orig=orig,shuffled=mean(scores),gain=mean(scores)-orig,
                p=(1+sum(c<=orig for c in scores))/(reps+1),changed=mean(changed),reps=reps)
def assess(test,candidate,ext,fn):
    book=candidate['learned_book'];out=loss(test,book,fn,ext)
    out.update(order=order(test,book,fn,ext),boundary=boundary_order(test,book,fn,ext),
               novel_comma_lines=loss([r for r in test if r.comma],book,fn,ext))
    if test[0].gold:out['true_recovery']=accuracy(test,book,fn)
    c=C.Counter(k for r,code,y in known(test,book,fn)[0]for k in code)
    out['mean_pair_agreement']=mean(sum(v for k,v in c.items()if p[k]==q[k])/max(1,sum(c.values()))for p,q in itertools.combinations(candidate['keys'],2))
    return out
def run(rows,m,e):
    tr=select(rows,'train');va=select(rows,'validation');te=select(rows,'test')
    structure=scan(tr);results=[]
    for q in structure['parses']:
        fn=lambda s:parse(s,set(q))
        results.append(fit_candidate(tr,va,fn,m,q))
    base=next(x for x in results if not x['active'])
    candidates=[x for x in results if x['active']]
    out=dict(layout={k:metadata(select(rows,k)) for k in ['train','validation','test']},
             candidate_count=len(candidates),candidates=results,baseline=assess(te,base,e,lambda s:parse(s,set())))
    if candidates:
        best=min(candidates,key=rank);q=best['active']
        out['selected']=q;out['test']=assess(te,best,e,lambda s:parse(s,set(q)))
    return out
if __name__=='__main__':
    l=sys.argv[1];m=lm(l);e=independent(l);rows=take()
    output={}
    for shape in [1,2,0]:
        if shape:
            pos,meta=encrypt(rows,l,shape)
            sets=[('positive'+str(shape),pos),('negative'+str(shape),negative(pos,shape))]
        else:
            sets=[('manuscript',rows)];meta=None
        for tag,case in sets:
            z=run(case,m,e)
            if meta:z['planted']=meta
            output[tag]=z
            v=z.get('test',{})
            print(l,tag,z.get('candidate_count'),z.get('selected'),v.get('true_recovery'),v.get('bits_per_decoded'),v.get('order',{}).get('gain'),v.get('boundary',{}).get('gain'),flush=True)
            write(HOME/('prefix_'+l+'.json'),output)


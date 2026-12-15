"""Conditional randomization of word order with frozen keys. Exploratory, not semantic validation."""
from homophone import *
def from_saved(rows,language,case,mode='learned',file='unknown'):
    keys=json.loads(Path(file+'_keys_'+language+'.json').read_text())[mode+'_'+case]['state_keys']
    if mode=='learned': slots,(g,names)=infer(phase(rows,'train'))
    else:_,slots,(g,names)=build_dict(tab)
    key=''.join(keys[ST[k]][name] for k,name in zip(g,names))
    return {w:''.join(key[i] for i in ix) for w,ix in slots.items()}
def shuffle_eval(rows,lexicon,model,reps=499):
    # Keep positions of unknowns, two-letter and one-letter outputs exactly fixed. Shuffle only
    # held-out tokens with equal decoded widths; condition additionally on glyphs if specified.
    labels=[]; chars=[]; positions=[]; trios=[];widths=[]
    for pg,idx,t,ws in rows:
        context=[]
        for w in ws:
            if w not in lexicon:context=[];continue
            s=lexicon[w];i=len(labels)
            labels.append((pg,w));widths.append(len(s))
            for j,c in enumerate(s):
                chars.append(ALPH.index(c));positions.append(2*i+j)
                context.append(len(chars)-1)
                if len(context)>=3:trios.append(context[-3:])
    positions=np.asarray(positions); tri=np.asarray(trios).T;col=np.zeros(2*len(labels),dtype=np.int32)
    col[positions]=np.asarray(chars)
    c3=positions[tri]
    n=len(labels)
    assert c3.shape[0]==3
    lm3=model[2]
    def score(ids):
        x=col[2*ids[c3//2]+c3%2]
        return float(-lm3[x[0],x[1],x[2]].mean())
    s=score(np.arange(n))
    def evaluate(mode):
        groups=C.defaultdict(list)
        rng=np.random.default_rng(11988)
        for i,(pg,w) in enumerate(labels):
            extra={'all':(), 'first':(w[0],),'last':(w[-1],),'both':(w[0],w[-1]),'first2_last2':(w[:2],w[-2:])}[mode]
            groups[pg,widths[i],*extra].append(i)
        # Vectorized random permutations within groups, using sort by group + independent jitter
        concat=np.array(list(itertools.chain.from_iterable(groups.values())))
        base=np.repeat(np.arange(len(groups)),[len(v) for v in groups.values()])
        inv=np.argsort(concat)
        ident=np.array([lexicon[w] for _,w in labels])
        cost=[];moved=[]
        for _ in range(reps):
            ix=concat[np.argsort(base+rng.random(n))[inv]]
            cost.append(score(ix));moved.append(float(np.mean(ident[ix]!=ident)))
        return dict(test_bpc=s,mean_shuffled=mean(cost),gain_bits=mean(cost)-s,
            changed_decoded_fraction=mean(moved),p_lower=(1+sum(v<=s for v in cost))/(reps+1),
            n_tokens=n,n_trigrams=c3.shape[1],reps=reps)
    return {k:evaluate(k) for k in ('all','first','last','both','first2_last2')}
def bestkeys(rows,lang,case,k=8):
    # Independent optimization starts, no genuine key provided.
    stats={};model=lm(lang);test=phase(rows,'test');train=phase(rows,'train')
    slots,(g,names)=infer(train);buf=encode(train,slots,g,model)
    os=subprocess.check_output(['./homophone','82418',str(k),'75000','1.04'],input=buf).decode().splitlines()
    ks=sorted([(float(r.split()[0]),r.split()[1])for r in os],reverse=True)
    cnt=C.Counter(w for _,_,_,ws in test for w in ws if w in slots)
    def decode(k,w):return ''.join(k[i] for i in slots[w])
    def agree(key1,key2):return sum(c for w,c in cnt.items() if decode(key1,w)==decode(key2,w))/sum(cnt.values())
    pair=[agree(i[1],j[1]) for i,j in itertools.combinations(ks,2)]
    un=dict(sorted(cnt.items(),key=lambda x:-x[1])[:16])
    return dict(starts=k,mean_pair_agreement=mean(pair),min_pair_agreement=min(pair),
                max_pair_agreement=max(pair),top2_agreement=agree(ks[0][1],ks[1][1]),
                top3_readings={w:[decode(ks[i][1],w) for i in range(3)] for w in un})
if __name__=='__main__':
    import sys
    lang=sys.argv[1];obs=list(read());enc,truth,_=encrypted(obs,lang,45619 if lang=='la' else 63292)
    E={};R={}
    for case,rows in [('positive',enc),('manuscript',obs)]:
        z=from_saved(rows,lang,case)
        E[case]=shuffle_eval(phase(rows,'test'),z,lm(lang),499)
        print(case,E[case],flush=True)
        write('conditional_'+lang+'.json',E)
    for case,rows in [('positive',enc),('manuscript',obs)]:
        R[case]=bestkeys(rows,lang,case,8)
        print(case,R[case],flush=True)
        write('stability_'+lang+'.json',R)


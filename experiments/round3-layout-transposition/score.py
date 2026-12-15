"""Position-conditioned word order test using only associative scores, not candidate letters."""
from controls import *
assert sha(D/'PLAN.txt')=='a55d4d6f113e6d07909574a5765a904c3c04b4623a23b6183d81ff3c8ab48504'
assert sha(D/'geometry.py')=='eed3a85c2ed92f7aa94fb50cab18164c94877e9dd9ddafa5235e4cbafb832098'
assert sha(D/'controls.py')=='3628ca00c0c0ba16d7f7676ae03a6aba480c2f475150a4d06e51037aea55a63f'
REPS=999
def templates(rows,section,variant):
    known=[i for i,r in enumerate(rows)if (variant!='complete'or r.complete)and r.section=='H']
    pick=[i for i,r in enumerate(rows)if (variant!='complete'or r.complete)and r.section==section]
    train=[rows[i]for i in known];target=[rows[i]for i in pick]
    assert set(s.sheet for s in train).isdisjoint(s.sheet for s in target)
    assert not set(known)&set(pick)
    groups=defaultdict(list);edges={r:[]for r in PATHS};pos=0;owner=[]
    for strip in target:
        for lane,data in enumerate((strip.a,strip.b)):
            for j,w,x in data:
                key=(strip.sheet,lane,j,len(w)if variant=='length'else None)
                groups[key].append(pos);pos+=1
        for r in PATHS:
            path=order(strip,r);base=pos-len(path)
            edges[r].extend((base+a,base+b) for a,b in zip(path,path[1:]))
        owner.extend([strip.sheet]*(len(strip.words)-1))
    shifts=np.tile(np.arange(pos,dtype=np.int16),(REPS+1,1))
    rng=np.random.default_rng(921198100+ord(section))
    for indices in groups.values():
        if len(indices)==1:continue
        idx=np.array(indices,dtype=np.int16)
        shifts[1:,idx]=idx[np.argsort(rng.random((REPS,len(indices))),axis=1)]
    assert np.all(np.sort(shifts,axis=1)==shifts[0])
    for r in PATHS:assert len(edges[r])==pos-len(pick)
    sizes=Counter(map(len,groups.values()))
    base=dict(train_strips=len(train),train_words=sum(len(x.words)for x in train),
              test_strips=len(pick),test_words=pos,pairs=pos-len(pick),sheet_count=len(set(owner)),
              group_sizes=dict(sorted(sizes.items())),slot_movement=float((shifts[1:]!=shifts[0]).mean()),
              permutation_digest=hashlib.sha256(shifts.tobytes()).hexdigest())
    return known,pick,shifts,{p:np.asarray(e).T for p,e in edges.items()},owner,base
def train_pairs(rows,wordlines,known,path):
    pairs=[]
    for q in known:
        positions=order(rows[q],path)
        tokens=[wordlines[q][j] for j in positions]
        pairs.extend(zip(tokens,tokens[1:]))
    return pairs
def matrix(pairs,tokens):
    # Each unseen following type backs off to the same OOV base. Unseen previous types gain 0.
    # Channel 0: word ID; d>0: last d written units of the first word -> first d of second.
    dest=np.zeros((len(tokens),len(tokens)),np.float64)
    for d in (0,1,2):
        def a(w):return w[-d:]if d else w
        def b(w):return w[:d]if d else w
        counts=Counter((a(x),b(y))for x,y in pairs);left=Counter();right=Counter()
        for (i,j),n in counts.items():left[i]+=n;right[j]+=n
        idx={w:k+1 for k,w in enumerate(sorted(left))}
        idy={w:k+1 for k,w in enumerate(sorted(right))}
        gain=np.zeros((len(idx)+1,len(idy)+1),np.float64)
        for i,n in left.items():gain[idx[i],:]=math.log2(8/(8+n))
        for (i,j),n in counts.items():
            pc=(right[j]+.5)/(len(pairs)+.5*(len(idy)+1))
            gain[idx[i],idy[j]]+=math.log2(1+n/(8*pc))
        ix=np.asarray([idx.get(a(w),0)for w in tokens])
        iy=np.asarray([idy.get(b(w),0)for w in tokens])
        dest+=gain[np.ix_(ix,iy)]/3
    return dest
def summary(q):
    actual=float(q[0]);m=float(np.mean(q[1:]))
    return dict(observed=actual,permuted_mean=m,excess=actual-m,permuted95=np.percentile(q[1:],[2.5,97.5]).tolist(),
        p_upper=(1+int((q[1:]>=actual-1e-11).sum()))/len(q),
        p_lower=(1+int((q[1:]<=actual+1e-11).sum()))/len(q),
        digest=hashlib.sha256(np.round(q,10).astype('<f8').tobytes()).hexdigest())
def score(rows,wordlines,temp):
    known,pick,shifts,edges,owner,meta=temp
    flat=list(itertools.chain.from_iterable(wordlines[q]for q in pick))
    tokens=sorted(set(flat));idx={x:i for i,x in enumerate(tokens)}
    sequence=np.asarray([idx[x]for x in flat],dtype=np.int32)[shifts]
    ss={};local={};shores=sorted(set(owner));regions=np.array(owner)
    for route in PATHS:
        pairs=train_pairs(rows,wordlines,known,route)
        cost=matrix(pairs,tokens)
        i,j=edges[route];stat=cost[sequence[:,i],sequence[:,j]]
        ss[route]=stat.mean(axis=1)
        # Per-sheet means preserve the block unit; the primary statistic weights adjacent pairs.
        delta=stat[0,:]-stat[1:,:].mean(axis=0)
        local[route]=np.asarray([delta[regions==q].mean()for q in shores])
        del stat
    def contrast(s):return (s['x']+s['back_x']-s['row']-s['back_row'])/2
    loc=contrast(local)
    out=dict(layout=meta,scores={k:summary(v)for k,v in ss.items()},
             moved=float((sequence[1:]!=sequence[0]).mean()),
             primary=summary(contrast(ss)),forward=summary(ss['x']-ss['row']),
             bysheet={q:float(x)for q,x in zip(shores,loc)},equal_weight=float(loc.mean()))
    counts=Counter(owner)
    assert abs(sum(counts[k]*v for k,v in out['bysheet'].items())/len(owner)-out['primary']['excess'])<1e-9
    return out
def run():
    rows,stats=strips();check(rows)
    templates_by_test={variant:{z:templates(rows,z,variant)for z in 'BS'}for variant in ('position','length','complete')}
    results={}
    for src,case,data in fixtures(rows):
        name=src+'_'+case;out={}
        for var,tests in templates_by_test.items():
            out[var]={z:score(rows,data,t)for z,t in tests.items()}
        print(name,[(z,round(v['primary']['excess'],5),v['primary']['p_upper'],v['primary']['p_lower']) for z,v in out['position'].items()],flush=True)
        results[name]=out
    dump(results,'tests.json')
if __name__=='__main__':run()

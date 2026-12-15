"""Independent pair/order experiment. No interpolation of absent source words.
Representation of each token slot (opaque repeatable key, author/printed term).
"""
from collections import Counter,defaultdict
from roles import CLAIMS,SPECIFIC,classify
import numpy as np
import hashlib
M=9999
def sha(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def hits(rows,requested):
    edges=defaultdict(list)
    allslots=Counter()
    for key,row in rows:
        data=[(code,*classify(text)) for code,text in row]
        allslots.update(data)
        for j,((c,g,u),(d,h,v)) in enumerate(zip(data,data[1:])):
            if g+h in requested:
                edges[g+h].append((u,v,c,d,key,j))
    return edges,allslots
def nulls(obs,a):
    return {'mean':float(a.mean()), 'sd':float(a.std()),'q01_q50_q99':np.quantile(a,[.01,.5,.99]).tolist(),'ge':int(np.sum(a>=obs)),'le':int(np.sum(a<=obs)),'p_greater':(int(np.sum(a>=obs))+1)/(len(a)+1),'sha_i64':hashlib.sha256(a.astype('<i8').tobytes()).hexdigest()}
def evaluate(target,source,requested,m=M,seed=24752243):
    rng=np.random.default_rng(seed)
    src,_=hits(source,requested);dest,counts=hits(target,requested)
    ixs=sorted(counts)
    groups=defaultdict(list)
    for i,(code,role,word) in enumerate(ixs):
        if role!='?': groups[(role,counts[(code,role,word)])].append(i)
    # Same-frequency key permutation. A code is a distinct, consistent slot identity.
    indices={t:i for i,t in enumerate(ixs)}
    weights=np.array([counts[t] for t in ixs])
    norm=sorted({w for c,g,w in ixs if g!='?'})
    words={w:i+1 for i,w in enumerate(norm)}
    assign=np.array([words.get(w,0) for c,g,w in ixs],dtype='int32')
    changed=set()
    split={}
    for r,slots in groups.items():
        if len(set(assign[slots]))<2:continue
        changed.update(slots)
        split[r]=np.array(slots)
    sim,marginal,bytype=np.zeros((3,m),dtype=np.int64)
    observed=n=movable=types_seen=0
    ls=[];rs=[]
    source_types=set()
    pool=np.zeros((len(words)+1,len(words)+1),dtype='int8')
    for g in requested:
        for u,v,*_ in src[g]:
            source_types.add((u,v))
            if u in words and v in words:pool[words[u],words[v]]=1
    audit={}
    for g in requested:
        refs={(u,v) for u,v,*_ in src[g]}
        ds=dest[g]
        if not ds:
            audit[g]={'n':0,'source_occurrences':len(src[g]),'source_types':len(refs)}
            continue
        l=np.array([indices[(c,g[0],u)] for u,v,c,d,*_ in ds])
        r=np.array([indices[(d,g[1],v)] for u,v,c,d,*_ in ds])
        ls.extend(l);rs.extend(r)
        n+=len(l)
        movable+=sum(i in changed or j in changed for i,j in zip(l,r))
        u=np.array(assign[l]);v=np.array(assign[r])
        allowed=pool[u[:,None],v[None,:]]
        m1=int(sum(allowed.diagonal()))
        observed+=m1
        actual=set((u,v) for u,v,*_ in ds)
        types_seen+=len(actual&refs)
        source_u={z[0] for z in refs};source_v={z[1] for z in refs}
        audit[g]={'n':len(ds),'observed':m1,'distinct':len(actual),'matched_distinct':len(actual&refs),'source_occurrences':len(src[g]),'source_types':len(refs),'both_marginals_known':sum(u in source_u and v in source_v for u,v,*_ in ds),'variable_right_partners':int(np.count_nonzero(allowed.max(axis=1)!=allowed.min(axis=1))),'distinct_hit_loci':len(set(k for u,v,_,_,k,j in ds if (u,v) in refs)),'hit_commitment':sha(str([(k,j,u,v)for u,v,_,_,k,j in ds if (u,v) in refs]))}
        for j in range(0,m,200):
            vv=rng.permuted(np.tile(v,(min(200,m-j),1)),axis=1)
            marginal[j:j+len(vv)]+=pool[u,vv].sum(axis=1)
    l=np.array(ls,dtype=int);r=np.array(rs,dtype=int)
    assert int(pool[assign[l],assign[r]].sum())==observed
    live=np.array([i for i,(_,g,_) in enumerate(ixs) if g!='?'],dtype=int)
    # Whole-stream role-preserving occurrence shuffle. Repeated keys need not share assignment.
    groups_all=defaultdict(list)
    for i in live:groups_all[ixs[i][1]].extend([assign[i]]*weights[i])
    starts=Counter()
    positions={}
    for key,row in target:
        for j,(c,w) in enumerate(row):
            role,word=classify(w)
            if role!='?':
                positions[(key,j)]=(role,starts[role]);starts[role]+=1
    assert sum(starts.values())==sum(map(len,groups_all.values()))
    for j in range(0,m,100):
        nrow=min(100,m-j)
        sh=np.tile(assign,(nrow,1))
        for arr in split.values(): sh[:,arr]=rng.permuted(sh[:,arr],axis=1)
        bytype[j:j+nrow]=pool[sh[:,l],sh[:,r]].sum(axis=1)
        occ={role:rng.permuted(np.tile(arr,(nrow,1)),axis=1) for role,arr in sorted(groups_all.items())}
        for g in requested:
            if not dest[g]:continue
            ll=[positions[(lab,i)][1] for u,v,c,d,lab,i in dest[g]]
            rr=[positions[(lab,i+1)][1] for u,v,c,d,lab,i in dest[g]]
            sim[j:j+nrow]+=pool[occ[g[0]][:,ll],occ[g[1]][:,rr]].sum(axis=1)
    result={'roles':audit,'pairs':n,'observed':observed,'attested_distinct':types_seen,'type_movable':movable,'variable_right_partners':sum(x.get('variable_right_partners',0) for x in audit.values()),'primary_pair_margins':nulls(observed,marginal),'secondary_role_occurrence':nulls(observed,sim),'sensitivity_fixed_key_freq':nulls(observed,bytype),'draws':m,'seed':seed}
    result['clears_gate']=result['primary_pair_margins']['p_greater']<=.005 and result['variable_right_partners']>=20 and types_seen>=3
    return result
def summarize(r):
 return [r['observed'],r['pairs'],r['attested_distinct'],r['variable_right_partners'],*[tuple(round(r[k][metric],4) for metric in ('mean','p_greater')) for k in ('primary_pair_margins','secondary_role_occurrence','sensitivity_fixed_key_freq')],r['clears_gate']]


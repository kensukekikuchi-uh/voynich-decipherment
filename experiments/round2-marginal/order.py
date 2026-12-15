#!/usr/bin/env python3
"""Q20 final-leaf sensitivity & same-sheet identity tests; not a verbatim reproduction.
Uses ZL2b, ZL3b and IT2a. No claim about language, writing dates or semantics.
"""
import os
for n in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[n]='1'
import anchor as a
import numpy as np
import itertools,collections,re,json,math
D=a.D;PAGES=[str(i)+s for i in range(103,117) if i not in (109,110) for s in 'rv' if (i,s)!=(116,'v')]
LEFT=list(range(103,109));SEQ=[105,104,106,107,108,103]
HOPE=tuple(n-103 for n in SEQ)
PERM=np.array(list(itertools.permutations(range(6))),dtype=int)
X,Y=PERM[:,:-1],PERM[:,1:]
PUB=int(np.where((PERM==HOPE).all(axis=1))[0][0])
FNS=['ZL_ivtff_2b.txt','ZL3b-n.txt','IT2a-n.txt']
U={k:a.URLS[k] for k in FNS[1:]};U[FNS[0]]='https://www.voynich.nu/data/previous/ZL_ivtff_2b.txt'
# Functional tokens in Layfield & Davis fig. A3, transcribed from the frequency chart.
STOP=set('daiin chedy shedy ol chol aiin qokeey qokeedy chey qokain dar qokedy or qokaiin ar shey okaiin dain chor dal s qokal dy shol okeey al cheey otaiin otedy'.split())
def get(name,keep='drop'):
    # Drop unresolved token readings; record alternatives for weak spaces.
    pages=collections.defaultdict(list)
    types=collections.defaultdict(lambda:collections.defaultdict(list))
    for line,(kind,t) in a.raw(name).items():
        page=line[1:].split('.')[0]
        if page=='116v' or kind=='Lx':continue
        t=re.sub(r'<[^>]*>','',t.replace('<->','.'))
        # exclude an entire word with a marked alternate reading, not just the suspect letter
        t=re.sub(r'\[[^\]]*\]','?',t)
        t=t.replace('{','').replace('}','').replace("'",'').replace('@','?')
        if keep=='split':t=t.replace(',','.')
        if keep=='join':t=t.replace(',','')
        words=[w for w in t.split('.') if re.fullmatch(r'[a-z]+',w)]
        pages[page].extend(words);types[page][kind[:1]].extend(words)
    assert all(p in pages for p in PAGES)
    return pages,types
def mat(docs,min_df=2):
    df=collections.Counter(w for d in docs for w in set(d))
    feats=sorted(x for x,n in df.items() if n>=min_df)
    idx={w:j for j,w in enumerate(feats)}
    def matrix(ds):
        X=np.zeros((len(ds),len(idx)),float)
        for i,d in enumerate(ds):
            for w,count in collections.Counter(d).items():
                if w in idx:X[i,idx[w]]=count
        return X
    return matrix,matrix(docs),np.log(len(docs)/np.array([df[w] for w in feats]))
def gram(Z):
    Y=Z/np.maximum(np.linalg.norm(Z,axis=1)[:,None],1e-10)
    return Y @ Y.T
def get_metrics(nm,space):
    pages,types=get(nm,space)
    chunks=[]
    for p in types.values():
        for s in p.values():
            words=[w for w in s if w not in STOP]
            if len(words)<20:continue
            n=max(1,int(len(words)/40+.5))
            chunks.extend(words[round(i*len(words)/n):round((i+1)*len(words)/n)] for i in range(n))
    out={}
    docs=[pages[p] for p in PAGES]
    C,A,idf=mat(chunks)
    Z=C(docs)*idf
    # Left singular vectors U in the paper's term-by-document convention.
    # Recover them from the smaller document Gram matrix. Fold new pages as d U S^-1,
    # then apply S as in §29 for scoring, hence overall d U.
    B=A*idf
    val,V=np.linalg.eigh(B @ B.T)
    vals=np.sqrt(np.maximum(val[::-1],1e-15))
    U=B.T @ V[:,::-1]/vals
    out['lsi75']=gram(Z@U[:,:75])
    out['page_tf_idf']=gram(Z)
    out['lsi35']=gram(Z@U[:,:35])
    out['lsi150']=gram(Z@U[:,:150])
    out['lsi75_unscaled']=gram(Z@U[:,:75]/vals[:75])
    out['tf_all']=gram(mat(docs,min_df=1)[1])
    out['trigram']=gram(mat([[w[i:i+3] for v in doc for w in ['^'+v+'$'] for i in range(len(w)-2)] for doc in docs],1)[1])
    return out,dict(chunks=len(chunks),terms=A.shape[1],input_words=sum(map(len,docs)),stop_count=len(STOP))
def pairs(A,ends,starts):
    return A[np.ix_([PAGES.index(x) for x in ends],[PAGES.index(x) for x in starts])]
def ff(z):return round(float(z),6)
def ordering(scores,missing=0):
    win=int(np.argmax(scores));mx=scores.max();n_top=math.ceil(len(scores)*.1)
    at105=PERM[:,0]==2
    last=PERM[:,-1]==missing
    cond=dict(rank_pub=1+int(np.sum((scores>scores[PUB]+1e-10)&at105)),ending_here=bool(np.any(at105 & last & (scores>=max(scores[at105])-1e-10))))
    best_last=max(scores[PERM[:,-1]==missing])
    return dict(when_105_first=cond,best=[int(v+103) for v in PERM[win]],max=ff(mx),publication_score=ff(scores[PUB]),
          rank_published=int(1+np.sum(scores>scores[PUB]+1e-10)),rank_first_ending_here=int(1+np.sum(scores>best_last+1e-10)),
          n_top72_ending_here=int((PERM[np.argsort(-scores)[:n_top],-1]==missing).sum()),
          n_best_ties=int((np.abs(scores-mx)<1e-10).sum()))
def edge_scores(B,missing,when):
    kern=B.copy()
    if when=='zero':kern[missing]=0
    elif when=='unobserved':kern[missing]=np.nan
    elif when=='mean':kern[missing]=np.nanmean(B[(np.arange(6)!=missing)[:,None]&(~np.eye(6,dtype=bool))])
    elif when!='proxy':raise ValueError(when)
    return np.nanmean(kern[X,Y],axis=1)
def study(g,detail=False):
    # f116r is ONLY proxy for an outgoing edge or a control, never an observed f116v.
    outer=pairs(g,[str(219-j)+('r' if j==103 else 'v') for j in LEFT],[str(j)+'r' for j in LEFT])
    inner=pairs(g,[str(j)+'v' for j in LEFT],[str(219-j)+'r' for j in LEFT])
    actual=int((PERM==np.arange(6)).all(axis=1).nonzero()[0][0])
    v=inner[np.arange(6),PERM].mean(axis=1)
    out={'inner_pair':{'physical_mean':ff(v[actual]),'permuted_average':ff(v.mean()),
        'rank':int(1+np.sum(v>v[actual]+1e-10)), 'tail_720':int(np.sum(v>=v[actual]-1e-10)),
        'f103v_to_116r':ff(inner[0,0]),'its_row_rank':int(1+(inner[0,:]>inner[0,0]+1e-10).sum())}}
    current=pairs(g,[str(n)+'v' for n in LEFT+list(range(111,116))],
                  [str(n)+'r' for n in LEFT[1:]+list(range(111,117))])
    out['current_facing']=ff(np.diag(current).mean())
    out['current_confoliate']=ff(np.mean([g[i,i+1] for i in range(0,22,2)]))
    for method in ('zero','unobserved','mean','proxy'):
        order=ordering(edge_scores(outer,0,method))
        if method!='proxy':
            # Pseudo-blank the outgoing edge of *each* of the five other items, with
            # f116r proxy in lieu of its verso for these sensitivity checks only.
            rr=[ordering(edge_scores(outer,i,method),i)['rank_first_ending_here'] for i in range(1,6)]
            order['false_blank_first_ranks']=rr
        out[method]=order
    if detail:
        out['adjacency_outer_with_116r_proxy']=outer.round(6).tolist()
        out['adjacency_inside']=inner.round(6).tolist()
    return out
def summarize(tests):
    d={}
    for method in ('zero','unobserved','mean','proxy'):
        a=[r[method] for m in tests.values() for r in m['metrics'].values()]
        rr=[b for x in a for b in x.get('false_blank_first_ranks',[])]
        d[method]=dict(n=len(a),condition_105_end116=sum(x['when_105_first']['ending_here'] for x in a),condition_105_published=sum(x['when_105_first']['rank_pub']==1 for x in a),ending116=sum(x['rank_first_ending_here']==1 for x in a),matching_order=sum(x['rank_published']==1 for x in a),
           false_controls=len(rr),false_controls_placed_last=rr.count(1),
           publication_median_rank=float(np.median([x['rank_published'] for x in a])))
    return d
if __name__=='__main__':
    sources=a.files(U);tests={}
    for nm,spaces in itertools.product(FNS,['drop','split','join']):
        if nm=='IT2a-n.txt' and spaces!='drop':continue  # no weak separators in this edition
        q,info=get_metrics(nm,spaces)
        tests[nm+' '+spaces]=dict(info=info,metrics={name:study(g,name=='lsi75') for name,g in q.items()})
    result=dict(inputs=sources,published=SEQ,bifolia=[[i,219-i] for i in LEFT],summary=summarize(tests),tests=tests)
    (a.HERE/'order.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result['summary'])); print(json.dumps(tests[FNS[0]+' drop']))


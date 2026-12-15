#!/usr/bin/env python3
"""Physical interior pairs and independent illustration test, PLAN A/B."""
from layout import *
from ink import parse, FILES, transfile
import score
import numpy as np
import re, json, math, itertools, collections as co
from pathlib import Path
from functools import lru_cache

def rnd(a):return round(float(a),7)
def make_pairs():
    return {q:[(f'f{l}v',f'f{r}r') for l,r in ps] for q,ps in BIF.items()}
def similarity(v,w):
    dot=sum(v[k]*w.get(k,0) for k in v)
    den=math.sqrt(sum(a*a for a in v.values())*sum(b*b for b in w.values()))
    return dot/den if den else 0.
def group_info(Z):
    features=co.defaultdict(set)
    for l in Z.values():
        pg=l.loc.partition('.')[0]
        if pg not in LOOKUP:continue
        features[pg].add((l.hand,l.section))
    return {pg:next(iter(a)) for pg,a in features.items() if len(a)==1}
def orders(vals):
    return [list(a) for a in itertools.permutations(range(len(vals)))]
def permstats(mats,ns=19999):
    if not mats:return None
    total=sum(m.shape[0] for m in mats)
    gen=np.random.default_rng(450127)
    diag=sum(np.trace(m) for m in mats)/total
    randmean=sum(m.sum()/len(m) for m in mats)/total
    off=sum((m.sum()-np.trace(m))/(len(m)-1) for m in mats)/total
    scores=np.zeros(ns)
    nperm=1
    for m in mats:
        n=len(m);c=np.arange(n);u=np.array(orders(m),dtype=int)
        val=m[c[None,:],u].sum(1)
        nperm*=len(val)
        scores+=val[gen.integers(len(val),size=ns)]
    scores/=total
    base=dict(pairs=total,strata=len(mats),space=nperm,observed=rnd(diag),alternative_nonmatching=rnd(off),
              mean_including_diagonal=rnd(randmean),difference_vs_nonmatching=rnd(diag-off),
              p_lower=rnd((np.count_nonzero(scores<=diag+1e-12)+1)/(ns+1)),
              p_upper=rnd((np.count_nonzero(scores>=diag-1e-12)+1)/(ns+1)),
              random95=[rnd(x) for x in np.percentile(scores,[2.5,97.5])])
    if nperm<200000:
        exact=np.zeros(1)
        for m in mats:
            n=len(m);c=np.arange(n);u=np.array(orders(m),dtype=int)
            val=m[c[None,:],u].sum(1)
            exact=np.add.outer(exact,val).ravel()
        exact/=total
        base.update(p_exact_lower=rnd((exact<=diag+1e-12).mean()),p_exact_upper=rnd((exact>=diag-1e-12).mean()))
    return base
def inventories(a,medium='mask',strict=False):
    cond=(a['zl']==1)&(a[medium+'_gap']>=.525)
    if strict:cond&=(a['it']==1)&(a['rf']==1)
    out=co.defaultdict(co.Counter)
    for p,k in zip(a['page'][cond].tolist(),a['pair'][cond].tolist()):
        if p in LOOKUP:out[p][k]+=1
    return out
def assesstarget(training,study,features,groups):
    mats=[];sims=[];records=[];excluded=[];rows={};rare_lex={}
    for q,pairs in make_pairs().items():
        if q not in groups:continue
        freq=co.Counter()
        for pg,vals in training.items():
            if LOOKUP[pg]!=q:freq.update(vals)
        rare={k for k,n in freq.items() if 1<=n<=50};rare_lex[q]=sorted(rare)
        strata=co.defaultdict(list)
        for a,b in pairs:
            if b=='f115r' or a not in features or b not in features or features[a]!=features[b]:
                excluded.append([a,b,'hands/section not jointly fixed']);continue
            if min(sum(study[pg].values()) for pg in (a,b))<12:
                excluded.append([a,b,'less than 12 qualifying boundaries']);continue
            for pg in (a,b):
                hist={k:n for k,n in study[pg].items() if k in rare}
                N=sum(study[pg].values());k=sum(hist.values())
                rows[pg]=dict(n=N,rare=k,p=k/N,counts=hist)
            strata[features[a]].append((a,b))
        for (hand,section),v in sorted(strata.items()):
            if len(v)<2:
                excluded.append([*v[0],'no matched alternative']);continue
            d=np.array([[abs(rows[i]['p']-rows[j]['p']) for _,j in v] for i,_ in v])
            cosine=np.array([[similarity(rows[i]['counts'],rows[j]['counts']) for _,j in v] for i,_ in v])
            records.append(dict(quire=q,hand=hand,section=section,leaf_spreads=v,rate_difference=d.round(6).tolist(),
                                rare_cosine=cosine.round(6).tolist()))
            mats.append(d);sims.append(cosine)
    return dict(absolute_rate=permstats(mats),cosine=permstats(sims),retained=records,exclusions=excluded,
                page_counts=rows,external_rare_sets=rare_lex)
def assess(A,raw,Z):
    meta=group_info(Z)
    out={}
    for strict in (False,True):
        tr=inventories(A,'mask',strict)
        qq='three' if strict else 'zl'
        out[qq+'_mask']=assesstarget(tr,tr,meta,list(BIF))
        if raw is not None:
            rawct=inventories(raw,'raw',strict)
            out[qq+'_raw']=assesstarget(tr,rawct,meta,[13,20])
            out[qq+'_mask_same_quires']=assesstarget(tr,tr,meta,[13,20])
    return out

def cleanwords(filename):
    # Whole undoubted words only. Preserve neighbors of uncertain gaps as omitted units.
    rows=co.defaultdict(dict)
    for t in filename.read_text(encoding='latin1').splitlines():
        m=re.fullmatch(r'<(f[^.>]+)\.(\d+),(.P0)>\s*(.*)',t)
        if not m:continue
        page,num,kind,text=m.groups()
        text=text.replace('<->','|').replace('<~>','?')
        para='<%>' in text
        text=re.sub(r'<[^>]*>','',text)
        text=re.sub(r'\[[^\]]*\]','?',text).replace('{','').replace('}','').replace("'",'')
        words=[s for s in re.split(r'[.|]',text) if re.fullmatch('[a-z]+',s)]
        rows[page][int(num)]=(words,para)
    return rows
def transitions(path,n):
    rows=cleanwords(path)
    words={pg:[w for j in sorted(x) for w in x[j][0]] for pg,x in rows.items()}
    train=[txt for pg,txt in words.items() if LOOKUP.get(pg)!=13 and txt]
    counts=co.Counter(w for text in train for w in set(text))
    def weight(x):
        return {k:v*(1+math.log((1+len(train))/(1+counts.get(k,0)))) for k,v in co.Counter(x).items()}
    lhs=[f'f{x}v' for x in range(75,80)]
    rhs=[f'f{x}r' for x in range(84,79,-1)]
    pages=lhs+rhs+['f79r']
    u={pg:words.get(pg,[]) for pg in pages}
    if any(not u[x] for x in pages):return {'missing':[p for p in pages if not u[p]]}
    def cosine(a,b):return similarity(weight(u[a][-n:]),weight(u[b][:n]))
    m=np.array([[cosine(a,b) for b in rhs] for a in lhs])
    x=m[3];a=x[3];base=cosine('f78v','f79r')
    vals=np.array([sum(m[i,k] for i,k in enumerate(z)) for z in itertools.permutations(range(5))])
    s=np.trace(m)
    return dict(left=lhs,right=rhs,n=n,available={pg:len(u[pg]) for pg in pages},reference_pages=len(train),
                scores=m.round(7).tolist(),spout=rnd(a),current_facing=rnd(base),
                spout_rank=1+int((x>a+1e-12).sum()),spout_ties=int((np.abs(x-a)<=1e-12).sum()),
                trace=rnd(s),permutation_rank=1+int((vals>s+1e-12).sum()),permutation_ties=int((np.abs(vals-s)<=1e-12).sum()),
                p_upper=rnd((vals>=s-1e-12).mean()),total=len(vals),
                spout_shared=sorted(set(u['f78v'][-n:])&set(u['f81r'][:n])),
                bound_shared=sorted(set(u['f78v'][-n:])&set(u['f79r'][:n])))
def main():
    A=score.load()[0]
    raw=np.load(ROOT/'interior_raw.npz',allow_pickle=False)['raw'] if (ROOT/'interior_raw.npz').is_file() else None
    Z=parse(transfile(next(iter(FILES))))
    out=assess(A,raw,Z)
    words={tag:{n:transitions(transfile(tag),n) for n in (40,20,80)} for tag in FILES}
    (ROOT/'pairs.json').write_text(json.dumps(dict(physical=out,spout=words),indent=2,allow_nan=False)+'\n')
    for name,item in out.items():print(name,item['absolute_rate'],item['cosine'])
    for tag,d in words.items():
        for n,item in d.items():
            print(tag,n,{k:item.get(k) for k in ('spout','current_facing','spout_rank','spout_ties','permutation_rank','permutation_ties','p_upper','missing')})
if __name__=='__main__':main()


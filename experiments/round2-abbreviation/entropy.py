"""Paired held-out line entropy and repetition analysis. No plaintext interpretation."""
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
from prepare import *
from fetch import verify
import numpy as np
import sys,math,bisect
from collections import Counter,defaultdict
NBOOT=2000
OUT=HERE/'entropy.json'
def ci(a):return [float(x) for x in np.percentile(a,[2.5,97.5])]
def h2(x):
    # rows index preceding glyph, columns following glyph
    c=x.sum(axis=-1,keepdims=True)
    return -(x*np.log2(np.maximum(x,1)/np.maximum(c,1))).sum(axis=(-2,-1))/np.maximum(x.sum(axis=(-2,-1)),1)
def fly(rows,side,mapper=None):
    '''Sequence (group, within-line string)'''
    return [(r.group,''.join(r.get(side)).translate(mapper or {})) for r in rows]
def above(rows,side):
    counts=Counter(''.join(s for g,s in fly(rows,side)))
    keep=set(sorted(counts,key=lambda i:(-counts[i],i))[:18])
    return {ord(k):'?' for k in 'abcdefghijklmnopqrstuvwxyz~'+''.join(chr(i)for i in range(0xe100,0xe400))if k not in keep}
def stats(data,draws=None):
    glyphs=Counter(''.join(s for g,s in data));gl={x:i for i,x in enumerate(sorted(glyphs))}
    groups={x:i for i,x in enumerate(sorted(set(g for g,s in data)))};n=len(gl)
    a=np.zeros((len(groups),n,n),float);rep=0;rep4=0;avail=0;avail4=0;recv=0
    for g,s in data:
        for x,y in zip(s,s[1:]):a[groups[g],gl[x],gl[y]]+=1
        grams=[s[j:j+4]for j in range(len(s)-3)]
        rep+=len(grams)-len(set(grams));avail+=len(grams)
        rep4+=sum(s[j:j+4]==s[j+4:j+8] for j in range(len(s)-7));avail4+=max(0,len(s)-7)
        recv+=sum(s[j:j+2]==s[j+2:j+4]for j in range(len(s)-3))
    h=float(h2(a.sum(axis=0)));probs=np.array(list(glyphs.values()))/sum(glyphs.values())
    d=dict(lines=len(data),groups=len(groups),glyphs=sum(glyphs.values()),alphabet=n,
           H1=float(-np.dot(probs,np.log2(probs))),H2=h,pairs=int(a.sum()),same_next_count=int(np.trace(a.sum(axis=0))),
           same_next_rate=float(np.trace(a.sum(axis=0))/a.sum()),repeated_4gram_count=rep,windows4=avail,
           repeated_4gram_rate=rep/avail,abab_count=recv,abab_rate=recv/avail,
           abcdabcd_count=rep4,windows8=avail4,abcdabcd_rate=rep4/avail4)
    if draws is None:return d
    assert len(groups)==draws.shape[1]
    res=[]
    for i in range(0,len(draws),125):
        w=(draws[i:i+125]@a.reshape(len(groups),-1)).reshape((-1,n,n))
        res.extend(h2(w))
    d['H2_boot95']=ci(res)
    return d,np.asarray(res)
def words(rows,idx):
    ww=[r.get(idx)for r in rows]
    m=sum(map(len,ww));number=sum(len(w)-1 for w in ww)
    freq=Counter(j for w in ww for j in w)
    equal=sum(a==b for w in ww for a,b in zip(w,w[1:]))
    baseline=sum(c*(c-1)for c in freq.values())/(m*(m-1))
    return dict(words=m,vocab=len(freq),word_pairs=number,word_equal=equal,word_equal_rate=equal/number,
                global_equal_rate=baseline,within_line_adjacent_vs_global_equal=(equal/number)/baseline)
def boot(rows):
    n=len(set(x.group for x in rows))
    return np.random.default_rng(30717+n).multinomial(n,np.ones(n)/n,NBOOT).astype(float)
def matched(rows,target):
    # Pair without replacement, using only lengths. Longest target first; choose the shortest
    # historical line long enough for *all* representations. When none is long enough,
    # shorten all representations AND the Voynich target to the same length.
    pool=sorted((min(len(''.join(x.get(i)))for i in range(3)),x.key,j)for j,x in enumerate(rows))
    assert len(pool)>=len(target)
    c=[[]for _ in range(3)];v=[];complete=0
    for g,s in sorted(target,key=lambda e:-len(e[1])):
        i=bisect.bisect_left(pool,(len(s),'',-1))
        if i==len(pool):i-=1
        avail,_,j=pool.pop(i);common=min(len(s),avail)
        v.append((g,s[:common]));complete+=common==len(s)
        for side in range(3):c[side].append((rows[j].group,''.join(rows[j].get(side))[:common]))
    return dict(matching_lines=len(v),full_length=complete,VM=stats(v),
                **{name:stats(entries) for name,entries in zip(['expanded','mark','omit'],c)})
def evaluate(name,allrows,extra,refs):
    split=phases([x.group for x in allrows],name)
    train=[x for x in allrows if split[x.group]=='fit'];test=[x for x in allrows if split[x.group]=='test']
    assert not(set(x.group for x in test)&set(x.group for x in train))
    out=dict(encoding_audit=extra,groups=split,heldout_lines=len(test),heldout_groups=len(set(x.group for x in test)),fit_lines=len(train),
       changed_words=sum(w[0]!=w[1] for l in test for w in l.words),
       test_line_hash=stable('\n'.join(x.key for x in test)))
    draws=boot(test)
    for i,label in enumerate(['expanded','mark','omit']+(['distinct_signs']if name=='French'else[])):
        d,r=stats(fly(test,i),draws);d.update(words(test,i));d['top18plusOther']=stats(fly(test,i,above(train,i)))
        if i==0:base=r
        else:
            d['H2_minus_expanded']=d['H2']-out['expanded']['H2']
            d['H2_minus_expanded_boot95']=ci(r-base)
        out[label]=d
    out['matched']={k:matched(test,fly(ref,0))for k,ref in refs.items()}
    return out
def main(D,V):
    verify(D)
    refs={'singleton':vw(V),'P0_grouped':vw(V,True)}
    res={'n_bootstrap':NBOOT,'benchmarks':{},'controls':{}}
    for key,rows in refs.items():
        d,s=stats(fly(rows,0),boot(rows));d.update(words(rows,0));res['benchmarks'][key]=d
        print(key,d,flush=True)
    assert abs(res['benchmarks']['singleton']['H2']-2.1757025756959036)<1e-5
    assert abs(res['benchmarks']['P0_grouped']['H2']-2.3855216633596186)<1e-5
    for n in ('F120','F001','F292','F167','PPEA-F-text','PPEA-L-text','French'):
        rows,inf=french(D/'French.zip')if n=='French' else (ppea if n.startswith('PPEA') else german)(D/(n+'.xml'))
        r=evaluate(n,rows,inf,refs);res['controls'][n]=r
        print(n,'words changed',r['changed_words'],r['expanded']['words'],'H2',*(round(r[t]['H2'],4)for t in ['expanded','mark','omit']),'paired mark ΔCI',r['mark']['H2_minus_expanded_boot95'],'omit ΔCI',r['omit']['H2_minus_expanded_boot95'],flush=True)
    write(OUT,res)
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2])if len(sys.argv)>2 else HERE.parent/'ZL3b-n.txt')

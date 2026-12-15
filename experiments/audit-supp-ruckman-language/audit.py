"""Run the fixed Phase 10 structural audit without executing any code from the author's ZIP."""
import ast
import hashlib
import itertools
import json
import math
import os
import random
import re
import sys
import zipfile
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROUND = Path(sys.argv[1]).resolve() if len(sys.argv)>1 else HERE.parent/'round43-ruckman'
RAW = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else HERE.parent.parent/'voy_marginal'
MANIFEST='9f4658c73e7a68b8d8848a870667fa6b1e7b54feeeed06d5bb6e0202ee184dd1'
REVS=['m43init.zip','m43v2.zip','m43repo.zip']
assert os.environ.get('PYTHONHASHSEED')=='0'

def digest(x):
    if isinstance(x,str): x=x.encode()
    return hashlib.sha256(x).hexdigest()

def verify():
    lock=ROUND/'SHA256SUMS'
    assert digest(lock.read_bytes())==MANIFEST
    for row in lock.read_text().splitlines():
        h,p=row.split()
        assert digest((ROUND/p).read_bytes())==h,p
    d=json.loads((ROUND/'inputs.json').read_text())
    for p,table in d.items(): assert digest((RAW/p).read_bytes())==table['sha256'],p
    return dict(source=MANIFEST, text_files=len(lock.read_text().splitlines()), raw_files=len(d))

def members(p):
    with zipfile.ZipFile(RAW/p) as z:
        return {i.filename.split('/',1)[1]: z.read(i) for i in z.infolist() if not i.is_dir()}

def snippet(raw,n):
    s=raw.decode().replace('\r\n','\n')
    for i,l in enumerate(s.splitlines()):
        if re.fullmatch(r'#{2,3} Phase 10:.*',l):break
    else: raise ValueError(n)
    sample=next(l[2:] for l in s.splitlines()[i+1:] if l.startswith('> '))
    return [x.lower().split() for x in sample.split('...') if x.strip()]

def public_history(documents):
    all_curr=documents[REVS[-1]]
    results={}
    for file, mapping in documents.items():
        texts={name:snippet(mapping[name],name) for name in ('README.md','METHODOLOGY.md')}
        results[file]=dict(members=len(mapping),
                           changes=sorted(k for k in mapping.keys()|all_curr.keys() if mapping.get(k)!=all_curr.get(k)),
                           quotes={p:dict(words=[len(t) for t in q],fingerprints=[digest(' '.join(x)) for x in q]) for p,q in texts.items()},
                           quotefiles={p:digest(mapping[p]) for p in texts},
                           phase10_results=sorted(k for k in mapping if ('phase10' in k.lower() and ('result' in k.lower() or k.lower().endswith('.json')))))
    return results

def config(blob):
    tree=ast.parse(blob.decode())
    want={'SIGLA_PREFIX_MAP','SIGLA_SUFFIX_MAP','LATIN_CORPUS_TOKENS_LARGE','FOLIO_LIMIT_DEMO','BEAM_WIDTH_TRIGRAM'}
    return {n.targets[0].id:ast.literal_eval(n.value) for n in tree.body
            if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id in want}

def manuscript(blob,local=False):
    sets={};lang={};lines={}
    for raw in blob.decode('utf8').splitlines():
        hit=re.match(r'^<(f\d+[vr]\d?)>\s*(.*)$',raw)
        if hit:
            folio,meta=hit.groups()
            sets[folio]=[]; lines[folio]=[]; lang[folio]=None
        elif raw.lstrip().startswith('<!'):
            meta=raw
        else:
            body=re.match(r'^<(f\d+[rv]\d?\.\d+),[^>]+>\s*(.*)$',raw)
            if not body: continue
            line,text=body.groups()
            # These locus IDs all have numeric fields: the public parser's
            # regexp fails to read the prefix of P/L from this field -> P.
            text=re.sub(r'<![^>]*>|<\$>','',text).replace('<->',' ').replace('<~>',' ')
            text=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',text)
            if local and line=='f1r.2':
                assert text.count('cthar,dan')==1
                text=text.replace('cthar,dan','cthar.dan')
            text=re.sub(r'@\d+;?','',text)
            text=re.sub(r'[^a-z ]','',text.lower().replace('.',' ').replace('\t',' '))
            forms=text.split()
            sets[folio].extend(forms)
            lines[folio].extend((line,n+1) for n in range(len(forms)))
            continue
        if l:=re.search(r'\$L=([AB])',meta):
            if 'folio' in locals():
                lang[folio]=l[1]
    return {f:(v,lines[f]) for f,v in sets.items() if v and lang[f]=='A'}

def productive(w):
    words=sorted(x for x,n in Counter(w).items() if n>=2)
    n,L=len(words),len(set(''.join(words)))
    def score(get):
        b=Counter(get(x,i) for x in words for i in range(1,min(len(x),5)))
        return set([a for a,k in b.most_common() if k>=10 and k/max(.01,n/max(1,L**len(a)))>2][:30])
    return score(lambda a,i:a[:i]),score(lambda a,i:a[-i:])

def enc(x,prep,suf):
    left=max((i for i in range(1,min(5,len(x)-1)+1) if x[:i] in prep),default=0)
    right=max((i for i in range(1,min(5,len(x)-left-1)+1) if x[-i:] in suf),default=0)
    return x[:left], x[-right:] if right else ''

class Trigrams:
    def __init__(self,training,cfg):
        self.n=len(training);self.voc=set(training);self.one=Counter(training)
        self.pre=cfg['SIGLA_PREFIX_MAP']; self.suf=cfg['SIGLA_SUFFIX_MAP'];self.limit=cfg['BEAM_WIDTH_TRIGRAM']
        self.index=defaultdict(list)
        self.bigrams=Counter();self.next=Counter()
        for a,b,c in zip(training,training[1:],training[2:]):
            self.bigrams[a,b]+=1
            self.next[a,b,c]+=1
        self.head=Counter(training[:-2])
        for w in self.voc:
            if len(w)<2:continue
            P=[p for p,latin in self.pre.items() if any(w.lower().startswith(k) for k in latin)] or ['']
            S=[s for s,latin in self.suf.items() if any(w.lower().endswith(k) for k in latin)] or ['']
            for p,s in itertools.product(P,S):self.index[p,s].append(w.lower())
    @lru_cache(maxsize=None)
    def words(self,p,s):
        cand=self.index.get((p,s)) or self.index.get((p,'')) or self.index.get(('',s)) or [x for x,_ in self.one.most_common(50)]
        return sorted(cand,key=lambda x:-self.one[x])[:20]
    @lru_cache(maxsize=None)
    def lp(self,a,b,c):
        if self.next[a,b,c]:
            return math.log(self.next[a,b,c]/self.bigrams[a,b])
        if self.bigrams[b,c]:
            return math.log(.4*self.bigrams[b,c]/self.head[b])
        return math.log(.1*(self.one.get(c,1)/self.n))
    def emit(self,feat):
        rank=[(0.,('<START>','<START>'))]
        for p,s in feat:
            trial=[]
            for score,history in rank:
                for w in self.words(p,s):
                    trial.append((score+self.lp(*history[-2:],w), history+(w,)))
            rank=sorted(trial,key=lambda item:(-item[0],item[1]))[:self.limit]
        return list(rank[0][1][2:])

def where(line,words):
    return [i+1 for i in range(len(line)+1-len(words)) if line[i:i+len(words)]==words]

def score_docs(line,q,more):
    return dict(f1r_length=len(line),readme27=sum(a==b for a,b in zip(line,q[0])),
                readme27_diff=[i+1 for i,(a,b) in enumerate(zip(line,q[0])) if a!=b],
                readme_starts=[where(line,v) for v in q],
                meth45=sum(a==b for a,b in zip(line,more[0])),
                meth45_starts=where(line,more[0]))

def stats(chunks):
    fixed=0; agrees=0
    cold={'calid'+k for k in ('a','ae','us','um','i')}|{'frigid'+k for k in ('a','ae','us','um','i')}
    wet={'sicc'+k for k in ('a','ae','us','um','i')}|{'humid'+k for k in ('a','ae','us','um','i')}
    okay={'est':{'a','us','um'},'sunt':{'ae','i'}}
    seq=['est','frigida','et','humida','in','primo','gradu']
    for w in chunks:
        for i,(a,b,c,d,e,f,g) in enumerate(zip(*(w[j:] for j in range(7)))):
            if a not in okay or b not in cold or c!='et' or d not in wet or e!='in' or g!='gradu' or f not in {'primo','secundo','tertio','quarto'}:continue
            if any(b.removeprefix(root) in okay[a] and d.removeprefix(root2)==b.removeprefix(root)
                   for root in ('calid','frigid') for root2 in ('sicc','humid') if b.startswith(root) and d.startswith(root2)):
                agrees+=1
            if w[i:i+7]==seq:fixed+=1
    return agrees,fixed

def post_order(samples):
    grouped=[]
    for w in samples:
        s=defaultdict(list)
        for i,x in enumerate(w):s[len(x)].append(i)
        grouped.append(list(s.values()))
    empirical=Counter()
    for seed in range(45001,45200):
        rg=random.Random(seed)
        shifted=[]
        for w,groups in zip(samples,grouped):
            new=w[:]
            for idx in groups:
                words=[w[i] for i in idx]
                rg.shuffle(words)
                for j,x in zip(idx,words):new[j]=x
            shifted.append(new)
        empirical[stats(shifted)]+=1
    return dict(observed=stats(samples), after_output=dict(trials=199,counts=[(list(k),n) for k,n in sorted(empirical.items())]))

def main():
    lock=verify(); docs={p:members(p) for p in REVS}; source=docs[REVS[-1]]
    h=public_history(docs)
    cfg=config(source['src/voynich/core/config.py'])
    wiki=snippet(source['README.md'],'README'); more=snippet(source['METHODOLOGY.md'],'METHODOLOGY')
    assert list(map(len,wiki))==[27,8,3,4] and len(more[0])==45
    b=source['data/corpus/ZL3b-n.txt']
    native=manuscript(b); local=manuscript(b,local=True)
    words={x for v,_ in native.values() for x in v}
    affix=productive([x for v,_ in native.values() for x in v])
    feature={x:enc(x,*affix) for x in words}
    bins=defaultdict(list)
    for w in sorted(words):bins[(len(w),feature[w])].append(w)
    alt={w:pool[(i+1)%len(pool)] for pool in bins.values() for i,w in enumerate(pool)}
    w,at=native['f1r']
    assert [len(w),len(words),sum(len(v) for v,_ in native.values())]==[203,3762,10791]
    assert feature['cthar']==feature['cthor'] and 'cthor' in words
    assert w[17:19]==['cthar','cthardan']
    assert local['f1r'][0][17:20]==['cthar','cthar','dan']
    wl=local['f1r'][0]
    loc=dict(at=[at[17],at[18]], raw_forms=w[17:19], alternative=wl[17:20],
             f1r_base=len(w),f1r_local_split=len(wl), prefix_same_before_original_join=w[:18]==wl[:18],
             physical_locus='f1r.2', example_alt18=alt[w[17]],feature18=feature[w[17]],
             candidate18_support=sum(v.count(alt[w[17]]) for v,_ in native.values()))

    # Reuse only the frozen colleague's restricted data reconstruction.
    os.environ['VOY_MARG_DATA']=str(RAW)
    sys.path.insert(0,str(ROUND))
    from features import corpus
    revised={}; emitted=[]
    for v,g in ((1,1),(0,1),(1,0),(0,0)):
        data,edges=corpus(bool(v),bool(g)); model=Trigrams(data,cfg)
        f1=model.emit([feature[k] for k in w])
        out=score_docs(f1,wiki,more)
        out.update(tokens=len(data),types=len(set(data)),boundaries=edges,
                   doc_prefix_hash=digest(' '.join(f1[:45])),
                   mismatch_19_20_matches_meth=f1[18:20]==more[0][18:20])
        key=f'add{v}gap{g}'; revised[key]=out
        if key=='add1gap1':
            sub=model.emit([enc(k,*affix) for k in wl])
            loc.update(first_diff_or_none=next((i+1 for i,(a,b) in enumerate(zip(f1[:18],sub[:18])) if a!=b),None),
                       local19_20_same_as_original_19_twice=[o==f1[18] for o in sub[18:20]],
                       restored_align_same_after_join=sum(x==y for x,y in zip(f1[19:],sub[20:])),
                       restoration_opportunity=len(f1[19:]), local_meth_prefix_same=sum(a==b for a,b in zip(sub[:45],more[0])))
            comp={}
            for face,(forms,locations) in list(native.items())[:10]:
                baseline=model.emit([feature[k] for k in forms])
                swap=[alt[k] for k in forms]
                perturbed=model.emit([enc(k,*affix) for k in swap])
                assert all(len(a)==len(b) and feature[a]==feature[b] for a,b in zip(forms,swap))
                comp[face]=dict(tokens=len(forms),changed=sum(a!=b for a,b in zip(forms,swap)),
                                output_unchanged=baseline==perturbed,sha256=digest(' '.join(perturbed)))
                emitted.append(baseline)
            loc['example_forms_both_same']=bool(f1[17]==model.emit([feature[k] if i!=17 else feature[alt[k]] for i,k in enumerate(w)])[17])
    reported=json.loads((ROUND/'order.json').read_text())
    rawrows=reported['rows']
    order=dict(trials=len(rawrows),before_engine_hits=dict(agreement_at_least_5=sum(t[0]>=5 for t in rawrows),
                                                           exact_at_least_3=sum(t[2]>=3 for t in rawrows)),
               clear_historical_hits=dict(agreement_at_least_61=sum(t[4]>=61 for t in rawrows),
                                          agreement_sum=sum(t[4] for t in rawrows)),
               added_post_order=post_order(emitted))
    result=dict(inputs=lock, history=h, docs=revised, substitution=comp,
                sample_substitution_45=sum(k!=alt[k] for k in w[:45]),local_split=loc, order=order)
    assert [revised['add1gap1']['readme27'],revised['add1gap1']['meth45'],revised['add0gap0']['readme27']]==[25,45,27]
    assert [revised[k]['types'] for k in revised]==[1695,926,1685,914]
    assert len(comp)==10 and all(c['output_unchanged'] for c in comp.values())
    assert sum(c['changed'] for c in comp.values())==668 and comp['f1r']['changed']==154
    assert order['added_post_order']['observed']==(5,3)
    assert order['before_engine_hits']==dict(agreement_at_least_5=86,exact_at_least_3=100)
    print(json.dumps(result,sort_keys=True,indent=2))

if __name__=='__main__':
    main()

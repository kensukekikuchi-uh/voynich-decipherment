"""Cross-panel matched-drawing test for Voynich Beinecke MS 408.
Run in language/ with python 3 + numpy. Retrieves transcription only if missing.
Dataset references and interpretation in README-ja.md. No Latin sound values assumed.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import numpy as np, re, urllib.request, hashlib, csv, json, math, sys
ROOT=Path(__file__).resolve().parent
DIGEST={'ZL3b-n':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
'RF1b-er':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2',
'IT2a-n':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'}
def data(t):
    path=ROOT.parent/(t+'.txt')
    if not path.exists():path=ROOT/(t+'.txt')
    if not path.exists():
        req=urllib.request.Request('https://www.voynich.nu/data/'+t+'.txt',headers={'User-Agent':'MS408Research/1.0 (transcription comparison; public data)','Accept':'*/*'})
        with urllib.request.urlopen(req,timeout=90) as r:new=r.read()
        if hashlib.sha256(new).hexdigest()!=DIGEST[t]:raise ValueError((t,'check source version or download'))
        path.write_bytes(new)
    b=path.read_bytes()
    if hashlib.sha256(b).hexdigest()!=DIGEST[t]:raise ValueError((t,'version mismatch: compare published data and hash'))
    return b.decode('latin1').splitlines()
def clean(s,split=False):
    s=re.sub('<[^>]*>','',s.replace('<->','.')).replace('{','').replace('}','').replace("'",'')
    s=re.sub(r'\[([^]:]*):[^]]*\]',r'\1',s).replace(',','.' if split else '')
    return [w for w in s.split('.') if re.fullmatch('[a-z]+',w)]
def corpus(t,split=False):
    meta={}; loc={}; para=defaultdict(list); labels=defaultdict(list)
    for row in data(t):
        if not row.startswith('<'):continue
        key,txt=(row.split('>',1)+[''])[:2]; key=key[1:];txt=txt.strip()
        if '.' not in key:meta[key]=dict(re.findall(r'\$(.)=([^ >]+)',txt));continue
        locus,role=key.split(',');p,i=locus.split('.');i=int(i)
        w=clean(txt,split)
        loc[p,i]=(role[1:],w,txt)
        if role[1]=='P':para[p]+=w
        if role[1:]=='Lf':labels[p].append((i,''.join(w)))
    return meta,loc,para,labels
# Zandbergen q15/ and q19/. Exact coordinates encoded in IVTFF locus numbers, not word positions.
# 'same'=visual assessment only. No species identifications or substitutions fitted to text.
PAIRS=[
(8,'88r',[15],'15v','tentative'),(11,'88r',[25],'90r2','similar'),(22,'88v',[30],'94v','similar'),
(25,'89r1',[4],'57r','similar'),(26,'89r1',[5],'43v','tentative'),(28,'89r1',[13],'30r','similar'),
(31,'89r1',[26],'33r','similar'),(35,'89r2',[4],'35v','similar'),(40,'89r2',[17],'87v','tentative'),
(50,'89v2',[2],'10v','similar'),(52,'89v2',[4],'40v','tentative'),(54,'89v2',[6],'48v','same'),
(56,'89v2',[13],'24r','similar'),(61,'89v2',[28],'48r','same'),
(80,'99r',[20],'51r','similar'),(94,'99r',[46],'96v','similar'),(95,'99v',[2],'44r','similar'),
(110,'99v',[27,28],'34v','similar'),(116,'100r',[2],'96v','similar'),
(133,'100v',[3],'13v','similar'),(136,'100v',[6],'90v2','similar'),
(150,'101r',[],'30v','similar'),(150,'101r',[],'55v','similar'),(155,'101r',[],'49r','similar'),
(168,'101r',[],'4v','similar'),(188,'101v',[7],'37r','similar'),(203,'102r1',[],'37v','same'),
(204,'102r1',[],'1v','same'),(205,'102r2',[],'47v','same'),(206,'102r2',[],'32v','same'),
(209,'102r2',[],'53r','similar'),(212,'102r2',[21],'18v','same'),(213,'102r2',[22],'23r','same'),
(225,'102v2',[14],'36r','similar'),(240,'102v1',[17],'19r','same')]
def pack(w):
    # One unit per bench / pedestal / gallows in a bench; not assumed phonetic.
    for pat,c in [('ckh','K'),('cth','T'),('cfh','F'),('cph','P'),('ch','C'),('sh','S')]:w=w.replace(pat,c)
    return w
def stem(w):
    w=pack(w)
    return re.sub(r'^(qo|o|y)','',re.sub(r'(dy|y|am|om)$','',w))
@lru_cache(300000)
def ed(a,b):
    if a==b:return 1.0
    r=list(range(len(a)+1))
    for y in b:
        n=[r[0]+1]
        for i,x in enumerate(a):n.append(min(r[i]+(x!=y),r[i+1]+1,n[-1]+1))
        r=n
    return 1-r[-1]/max(len(a),len(b))
def fwords(words,kind):
    for word in words:
        if kind=='w':yield word
        elif kind=='stem':
            s=stem(word)
            if len(s)>=3:yield s
        else:
            w='^'+pack(word)+'$'
            for n in (2,3,4):
                for i in range(len(w)+1-n): yield w[i:i+n]
def idfs(para,kind):
    df=Counter()
    for p in para:df.update(set(fwords(para[p],kind)))
    return {w:math.log((len(para)+1)/(k+1))+1 for w,k in df.items()}
def vector(ws,idf,kind):
    v={w:(1+math.log(c))*idf.get(w,6) for w,c in Counter(fwords(ws,kind)).items()}
    z=math.sqrt(sum(x*x for x in v.values())) or 1
    return {w:x/z for w,x in v.items()}
def cos(a,b):
    if len(a)>len(b):a,b=b,a
    return sum(x*b.get(w,0) for w,x in a.items())
def link_stats(ls,ws):
    lsets={stem(l) for l in ls if len(stem(l))>=3}
    lw={l for l in ls}
    uw=set(ws)
    return [float(ws[0] in lw),float(bool(uw&lw)),max((ed(pack(l),pack(ws[0])) for l in ls),default=0.),
            max((ed(pack(l),pack(w)) for l in ls for w in uw),default=0.),float(bool(lsets&{stem(w) for w in uw}))]
def stats(observed,sim,names):
    sd=sim.std(axis=0);good=sd>1.e-10;mu=sim.mean(axis=0)
    z=(observed-mu)/np.where(good,sd,1);zs=(sim-mu)/np.where(good,sd,1)
    mx=zs.max(axis=1)
    def pv(b):return round((1+int(b.sum()))/(len(sim)+1),6)
    a={n:{'obs':round(float(x),6),'null':round(float(y),6),'z':round(float(q),3),'p_one':pv(sim[:,i]>=x-1.e-10),'p_maxT':pv(mx>=q-1.e-10) if good[i] else 1.} for i,(n,x,y,q) in enumerate(zip(names,observed,mu,z))}
    return a
def permute(x,strata,names,seed,nsim=49999):
    n=len(strata)
    rng=np.random.default_rng(seed)
    p=np.tile(np.arange(n),(nsim,1))
    for g in sorted(set(strata)):
        ids=np.array([i for i,t in enumerate(strata) if t==g])
        if len(ids)>1:p[:,ids]=ids[np.argsort(rng.random((nsim,len(ids))),axis=1)]
    observed=x[np.arange(n),np.arange(n)].sum(axis=0)
    sim=x[np.arange(n),p].sum(axis=1)
    return stats(observed,sim,names)
def main(t='ZL3b-n',split=False):
    meta,loc,para,labels=corpus(t,split)
    def Q(i):return 'Q15' if i<68 else 'Q19'
    queries=[]
    for i,p,idx,h,confidence in PAIRS:
        p='f'+p;h='f'+h
        assert all(loc[p,k][0]=='Lf' for k in idx)
        ls=[''.join(loc[p,k][1]) for k in idx if loc[p,k][1]]
        assert para[h] and para[p]
        queries.append([i,p,h,confidence,ls,meta[h].get('L','?'),meta[h].get('H','?'),idx])
    # Pre-fixed observation for image-specific cue: first word or any word on the correlated page.
    fn=t+('-split' if split else '')
    result={}
    with open(ROOT/(fn+'-pairs.csv'),'w',encoding='utf-8-sig') as f:
        c=csv.writer(f);c.writerow(['fragment','source','IVTFF_loci','herbal','visual_relation','label_candidates','Currier','hand','herbal_first_word','whole_label_found','best_EVA_bench_similarity','best_herbal_word'])
        for i,p,h,conf,ls,L,H,ix in queries:
            candidates=[(ed(pack(l),pack(w)),w) for l in ls for w in para[h]]
            best=max(candidates,default=('',''))
            c.writerow([i,p,';'.join(map(str,ix)),h,conf,';'.join(ls),L,H,para[h][0],';'.join(sorted(set(para[h])&set(ls))),*best])
    idf={k:idfs(para,k) for k in ('w','stem','ng')}
    for q in ['Q15','Q19','all']:
        allq=[z for z in queries if q=='all' or Q(z[0])==q]
        for mode in ['label','prose']:
            a=[z for z in allq if z[4] or mode=='prose']
            names=(['first_exact','any_exact','first_sim','any_sim','stem_exact','ng_cosine'] if mode=='label' else ['word_cosine','stem_cosine','ng_cosine'])
            x=np.zeros((len(a),len(a),len(names)))
            for u,(i,p,h,conf,ls,L,H,ix) in enumerate(a):
                queries_words=ls if mode=='label' else para[p]
                for v,(_,_,ref,*_) in enumerate(a):
                    values=link_stats(ls,para[ref]) if mode=='label' else []
                    for k in (['ng'] if mode=='label' else ['w','stem','ng']):
                        values.append(cos(vector(queries_words,idf[k],k),vector(para[ref],idf[k],k)))
                    x[u,v]=values
            strata=[(Q(i),L,H) for i,p,h,conf,ls,L,H,ix in a]
            test=permute(x,strata,names,seed=408015 if q=='Q15' else 408019 if q=='Q19' else 408000)
            result[(q+'_'+mode)]={'n':len(a),'n_sources':len({z[1] for z in a}),'n_targets':len({z[2] for z in a}),'strong_pair_n':sum(z[3]=='same' for z in a),'tests':test}
    print(fn)
    for key,v in result.items():
        print(key,v['n'],[(k,float(f"{y['obs']:.4f}"),float(f"{y['null']:.4f}"),y['z'],y['p_maxT']) for k,y in v['tests'].items()])
    json.dump(result,open(ROOT/(fn+'-tests.json'),'w'),indent=2)
if __name__=='__main__':
    for t,s in [('ZL3b-n',False),('ZL3b-n',True),('IT2a-n',False),('RF1b-er',False)]:main(t,s)

#!/usr/bin/env python3
"""Blind hidden-key attack + controls for Hebrew transposition inside words.
python3 bag_probe.py --fetch  (requires a local C++17 compiler; stdlib only).
Uses a separate train/holdout partition by bifolium for manuscript attack.
Thresholds are descriptive, not a blanket test of Hebrew of all eras.
"""
from pathlib import Path
import hashlib,random,collections,json,subprocess,sys,os,re,math,statistics
from collections import Counter,defaultdict
import probe as q
D=q.D
HERE=q.HERE
def ivt():
    d=defaultdict(list)
    for ln in (D/'CD2a-n.txt').read_text('latin1').splitlines():
        m=re.match(r'^<(f[^.>]+)\.([^>]+)>\s*(.*)$',ln)
        if not m:continue
        fol,code,p=m.groups()
        p=re.sub(r'<[^>]+>','',p.replace('<->','.'))
        p=re.sub(r'\[([^:\]]+):[^\]]+\]',r'\1',p)
        p=re.sub(r'@\d+;','?',p)
        p=p.replace('{','').replace('}','').replace("'",'').replace(',','.')
        d[fol].append([x for x in p.split('.') if x])
    assert {k:q.flatten(v) for k,v in d.items()}==q.ivt('CD2a-n.txt')
    return d
def rk():
    d=defaultdict(list)
    for ln in q.rks("voy.b.ann.wds").splitlines():
        if ln.startswith('<'):d[ln[1:].split()[0]].append(ln.split('>',1)[1].split())
    return d
def splits():
    d={}
    for ln in (D/'ZL3b-n.txt').read_text('latin1').splitlines():
        m=re.match(r'^<(f[^.>]+)>\s+<!.*?\$Q=(\S+).*?\$B=(\S+)',ln)
        if not m:continue
        key=m[2]+'/'+m[3]
        d[m[1]]=int(hashlib.sha256(key.encode()).hexdigest(),16)%5==0
    return d
def partition(data):
    assignments=splits()
    return tuple({k:v for k,v in data.items() if assignments[k]==t} for t in [False,True])
def words(x):return [w for p in x.values() for ln in p for w in ln]
def randcode(rng):
    t=list("ABCDEFGHIJKLMNOPQRSTUVWXYZ0")
    rng.shuffle(t);return dict(zip(sorted(set(chr(j) for j in range(ord('א'),ord('ת')+1))),t))
def control(gen,noise):
    rng=random.Random(8024)
    code=randcode(rng);noisegen=random.Random(736421)
    def enc(w):
        r=[code[x] for x in w];rng.shuffle(r)
        return ''.join(noisegen.choice(list(code.values())) if noisegen.random()<noise else z for z in r)
    g=[[enc(w) for w in ln] for ln in gen]
    # Verse boundary only. 50-verse blocks; no Genesis verse in Hebrew source model.
    allp={str(i//50):g[i:i+50] for i in range(0,len(g),50)}
    return ({k:v for k,v in allp.items() if int(k)%2==j} for j in [0,1]),{v:k for k,v in code.items()}

def permute_word_shapes(parts):
    # Swap glyph identities between different words conditional on multiplicity.
    # Preserves exactly: word lengths, shapes, global symbol counts in each partition.
    rng=random.Random(58386)
    def mix(part):
        ws=words(part);counts=[Counter(w) for w in ws]
        used=defaultdict(list)
        for i,c in enumerate(counts):
            for t,m in c.items():
                if t in '*?':continue
                used[m].append([i,t])
        for m,choices in sorted(used.items()):
            for _ in range(len(choices)*8):
                a,b=rng.choices(choices,k=2);i,x=a;j,y=b
                if y in counts[i] or x in counts[j]:continue
                del counts[i][x],counts[j][y]
                counts[i][y]=counts[j][x]=m;a[1]=y;b[1]=x
        out=[q.bag(c.elements()) for c in counts]
        assert q.profile(ws)==q.profile(out) and Counter(''.join(ws))==Counter(''.join(out))
        seq=iter(out)
        return {k:[[next(seq) for w in ln] for ln in pv] for k,pv in part.items()}
    return tuple(mix(part) for part in parts)

def model(lines):
    grams=Counter(q.bag(w) for row in lines for w in row)
    two=Counter((q.bag(a),q.bag(b)) for row in lines for a,b in zip(row,row[1:]))
    alphabet=sorted(set(''.join(grams)))
    char=Counter(''.join(w for row in lines for w in row))
    n=sum(char.values());prior={w:math.log(c/n) for w,c in char.items()}
    assert len(alphabet)==27 and len(grams)>20000
    return grams,two,alphabet,prior

def text(ct,alpha):
    return '\n'.join(str(v)+' '+str(len(w))+' '+' '.join(str(alpha.index(a)) for a in w) for w,v in sorted(ct.items()))
def attack(parts,models,seed,fix,rep,nstep):
    gr,_,dst,prior=models
    train=words(parts[0]);freq=Counter(''.join(train));freq.pop('*',None);freq.pop('?',None)
    src=[w for w,_ in freq.most_common(len(dst))]
    assert len(src)==len(dst) and set(fix)<=set(src)
    ct=Counter(q.bag(w) for w in train if all(c in src for c in w))
    args=[len(src),len(gr),len(ct),rep,nstep,len(fix),seed]
    fixed='\n'.join(str(src.index(c))+' '+str(dst.index(v)) for c,v in sorted(fix.items()))
    shell='\n'.join([' '.join(map(str,args)),fixed,text(gr,dst),text(ct,src)])+'\n'
    raw=subprocess.check_output([str(D/'bag_search')],input=shell.encode()).decode().splitlines()
    results=sorted([(float(t[0]),''.join(dst[int(j)] for j in t[1:])) for t in (x.split() for x in raw)],reverse=True)
    assert len(results)==rep
    best,K=results[0];k=dict(zip(src,K))
    assert len(set(K))==len(K) and all(k[c]==v for c,v in fix.items())
    # Re-score the optimum using exact sorted strings independently of 64-bit incremental hashing.
    nt=sum(gr.values());score=0
    for w,c in ct.items():
        b=q.bag(k[x] for x in w)
        lmult=math.lgamma(len(b)+1.)-sum(math.lgamma(m+1.) for m in Counter(b).values())
        score+=math.sqrt(c)*math.log(math.exp(lmult+sum(prior[y] for y in b))+(0.85/0.15)*gr[b]/nt)
    assert abs(best-score)<.0001,(best,score)
    return k,results

def lexical(ws,k,gr,seen):
    n=possible=hit=fresh=novel=0
    for w in ws:
        n+=1
        if w not in seen:fresh+=1
        if not all(z in k for z in w):continue
        possible+=1
        if q.bag(k[c] for c in w) not in gr:continue
        hit+=1
        if w not in seen:novel+=1
    return dict(total=n,eligible=possible,hits=hit,hit_rate_all=hit/n,unseen=fresh,unseen_hits=novel,unseen_rate=novel/fresh if fresh else None)

def context(data,k,models):
    gr,two,_,_=models
    def decode(w):
        if not all(t in k for t in w):return None
        s=q.bag(k[t] for t in w)
        return s if s in gr else None
    edges=[];slots=[]
    for page in data.values():
        active=[];links=[]
        for ln in page:
            prev=None
            for w in ln:
                x=decode(w)
                if not x:prev=None;continue
                if prev!=None:links.append((prev,len(active)))
                prev=len(active)
                active.append(x)
        if links:edges.append(links);slots.append(active)
    total=sum(len(e) for e in edges)
    def hits():return sum((s[a],s[b]) in two for s,p in zip(slots,edges) for a,b in p)
    obs=hits();g=random.Random(927413);xs=[]
    for _ in range(499):
        for s in slots:g.shuffle(s)
        xs.append(hits())
    return dict(pairs=total,hits=obs,rate=obs/total,permutation_mean=statistics.mean(xs),
           permutation_2p5_97p5=[sorted(xs)[12],sorted(xs)[486]],upper_tail=(1+sum(x>=obs for x in xs))/500)

def result(parts,models,seed,fix={},truth=None,rep=18,nstep=4500):
    key,res=attack(parts,models,seed,fix,rep,nstep)
    train,test=map(words,parts);freq=Counter(''.join(test));src=list(key.keys());gr=models[0]
    def concordance(x,y):
        return sum(freq[c] for c in x if x[c]==y[c])/sum(freq[c] for c in x)
    others=[dict(zip(src,v)) for score,v in res]
    hit_rates=[lexical(test,k,gr,set(train))['hit_rate_all'] for k in others]
    r=dict(restarts=rep,anneal_steps=nstep,seed=seed,fixed=fix,train_pages=list(parts[0]),test_pages=list(parts[1]),
      key=key,score=res[0][0],replications_of_best_key=sum(k==key for k in others),
      median_test_symbol_agreement_to_best=statistics.median(concordance(key,k) for k in others),
      train=lexical(train,key,gr,set(train)),test=lexical(test,key,gr,set(train)),test_context=context(parts[1],key,models),
      test_rate_min_median_max=[min(hit_rates),statistics.median(hit_rates),max(hit_rates)])
    if truth:
        r['truth']=dict(test_symbol_recovery=concordance(key,truth),full_keys=sum(k==truth for k in others),
                        recovered_characters=sum(v==truth[w] for w,v in key.items()))
    return r
def run():
    if '--fetch' in sys.argv:q.fetch()
    subprocess.run(['g++','-std=c++17','-O3',str(HERE/'bag_search.cpp'),'-o',str(D/'bag_search')],check=True)
    heb=q.lexicon();basis=[ln for n,v in heb.items() if n!='Gen' for ln in v]
    mdl=model(basis)
    raw=partition(rk());cd=partition(ivt())
    crib=json.loads((HERE/'results.json').read_text())['crib']['keys']
    out={}
    for i,p in enumerate([0,.05]):
        a,b=control(heb['Gen'],p);out['blind_control_'+str(i)]=result(tuple(a),mdl,401+i,truth=b)
    out['RK_B']=result(raw,mdl,403)
    out['RK_B_shape_preserved']=result(permute_word_shapes(raw),mdl,404)
    out['CD']=result(cd,mdl,405)
    for j,key in enumerate(crib):
        out['CD_crib_'+str(j+1)]=result(cd,mdl,406+j,fix=key,rep=10,nstep=2500)
    for k,r in out.items():
        print(k,*[round(x,5) for x in [r['train']['hit_rate_all'],r['test']['hit_rate_all'],r['test']['unseen_rate'],
            r['test_context']['rate'],r['test_context']['upper_tail'],r['median_test_symbol_agreement_to_best']]],r.get('truth',''))
    (HERE/'bag_results.json').write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
if __name__=='__main__':run()

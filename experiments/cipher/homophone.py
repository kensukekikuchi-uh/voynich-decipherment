"""Unknown state-conditioned homophone alphabets; no seed dictionary supplied to the solver."""
from cipher import *
from contextlib import redirect_stdout
from time import time
ST=('unigram','prefix','suffix')
def encrypted(rows,lang,seed=9712):
    with redirect_stdout(io.StringIO()):import naibbe_v2 as nv
    gmap={}; truth={s:{} for s in ST}
    random.seed(seed)
    # Conceal each state/table independently (18 separate keys). Keep both copies of dar paired.
    for state in ST:
        for table in nv.TABLES:
            perm=list(ALPH)
            random.shuffle(perm)
            if state=='unigram' and table in ('beta2','beta3'):
                j=perm.index('e');h=ALPH.index('e');perm[j],perm[h]=perm[h],perm[j]
            for pt,disguised in zip(ALPH,perm):
                k=state+'_'+table+'_'
                g=nv.placeholder_to_glyph[k+disguised]
                if g in truth[state]:assert truth[state][g]==pt
                truth[state][g]=pt
                gmap[k+pt]=g
    nv.bigram_catalog=nv.build_bigram_catalog(nv.ALPHABET,nv.TABLES,gmap)
    nv.unigram_glyphs=set(truth['unigram'])
    f='nathist_book16' if lang=='la' else 'divina_commedia'
    txt=''.join(c for c in nv.clean_line(Path('input/examples/'+f+'.txt').read_text()) if c in ALPH)[:51500]
    enc=nv.encrypt_naibbe(txt,nv.naibbe_tables,gmap,use_78=True)
    truth_map,_,_=build_dict(truth)
    assert ''.join(truth_map[w] for w in enc)==txt
    ret=[];pos=0
    for pg,i,typ,ws in rows:
        if pos>=len(enc):break
        ret.append((pg,i,typ,enc[pos:pos+len(ws)]));pos+=len(ws)
    return ret,truth_map,truth
def build_dict(t):
    d={};g=[];labels=[]
    for j,s in enumerate(ST):
        for symbol in sorted(t[s]):
            d[s,symbol]=len(g);g.append(j);labels.append(symbol)
    slot={w:(d['unigram',w],) for w in t['unigram']}
    P=t['prefix'];S=t['suffix']
    b=C.defaultdict(list)
    for x,y in itertools.product(sorted(P),sorted(S)):
        b[x+y].append((x,y))
    for w,e in b.items():
        if w in slot or len(e)!=1:continue
        x,y=e[0]
        slot[w]=(d['prefix',x],d['suffix',y])
    key=''.join(t[ST[j]][name] for j,name in zip(g,labels))
    return {w:''.join(key[i] for i in v) for w,v in slot.items()},slot,(g,labels)
def infer(rows,n=138,iters=12):
    # Learn inventories without the published glyph dictionary. Size budget only.
    freq=C.Counter(w for pg,i,t,ws in rows for w in ws if w!='?')
    u=dict(freq.most_common(n-1))
    rem={w:f for w,f in freq.items() if w not in u and len(w)>1}
    initP=C.Counter();initS=C.Counter()
    for w,c in rem.items():
        for i in range(1,len(w)):
            initP[w[:i]]+=c;initS[w[i:]]+=c
    P,S=initP,initS
    for _ in range(iters):
        PP=C.Counter();SS=C.Counter()
        for w,c in rem.items():
            items=[(w[:i],w[i:]) for i in range(1,len(w))]
            vals=[(P[x]+.03)*(S[y]+.03) for x,y in items]
            z=sum(vals)
            for (x,y),v in zip(items,vals):
                PP[x]+=c*v/z;SS[y]+=c*v/z
        P,S=PP,SS
    ids={};groups=[];names=[]
    for j,dd in enumerate((u,dict(P.most_common(n)),dict(S.most_common(n)))):
        for key in sorted(dd):
            ids[j,key]=len(names);groups.append(j);names.append(key)
    assert len(names)==n*3-1
    slots={x:(ids[0,x],) for x in u}
    scores={}
    for pre in sorted(x for j,x in ids if j==1):
        for suf in sorted(x for j,x in ids if j==2):
            w=pre+suf
            if w in u:continue
            score=P[pre]*S[suf]
            if scores.get(w,-1)<score:scores[w]=score;slots[w]=(ids[1,pre],ids[2,suf])
    return slots,(groups,names)
def symbol_rows(rows,slots):
    for pg,i,t,ws in rows:
        yield [slots.get(w,()) for w in ws]
def encode(train,slots,g,model):
    B=C.Counter()
    for row in symbol_rows(train,slots):
        a=b=-1
        for xs in row:
            if not xs:a=b=-1; continue
            for c in xs:
                B[c,-1,-1]+=1
                if b>=0:B[b,c,-1]+=1
                if a>=0:B[a,b,c]+=1
                a,b=b,c
    ids=[[i for i,x in enumerate(g) if x==j] for j in range(max(g)+1)]
    init={}
    for j,ix in enumerate(ids):
        # 138 slots in P/S; at most 6 assigned slots / letter, one duplicate merged for U.
        buf=list(range(A))*6
        if len(ix)==137:buf.remove(ALPH.index('e'))
        assert len(ix)==len(buf)
        init.update(zip(ix,buf))
    h=[f'{len(g)} {len(ids)}']+[f'{v} {init[i]}' for i,v in enumerate(g)]
    h+=[' '.join(map(str,x.flatten())) for x in model];h+=[str(len(B))]
    h+=['%d %d %d %d'%(*k,v) for k,v in sorted(B.items())]
    return ('\n'.join(h)+'\n').encode()
def shuffle(rows,seed):
    r=random.Random(seed);res=[]
    for pg,i,t,ws in rows:
        new=list(ws);r.shuffle(new);res.append((pg,i,t,new))
    return res
def attack_many(rows,language,mode,truth=None,runs=5,steps=70000,seed=40035,reg=1.04,shuffled=False,reps=100):
    if shuffled:rows=shuffle(rows,669)
    train,test=phase(rows,'train'),phase(rows,'test')
    if mode=='inventories':_,slots,(g,names)=build_dict(tab)
    elif mode=='learned':slots,(g,names)=infer(train)
    else:raise ValueError('mode')
    model=lm(language)
    buf=encode(train,slots,g,model)
    out=subprocess.check_output(['./homophone',str(seed),str(runs),str(steps),str(reg)],input=buf).decode().splitlines()
    res=[(float(r.split()[0]),r.split()[1]) for r in out]
    score,key=max(res)
    def decode_one(row,k):
        return ' '.join(''.join(k[ii] for ii in ids) if ids else '?' for ids in row)
    test_words=[w for _,_,_,ws in test for w in ws if w!='?']
    dec=[decode_one(z,key) for z in symbol_rows(test,slots)]
    train_dec=[decode_one(z,key) for z in symbol_rows(train,slots)]
    stats=dict(language=language,structure=mode,shuffled=shuffled,runs=runs,steps=steps,reg=reg,seed=seed,
               train_bpc=cross(nt(None,train_dec),model,ALPH)[2],test_valid_forms=len(test_words),
               test_decodable_forms=sum(w in slots for w in test_words),
               test_coverage=sum(w in slots for w in test_words)/len(test_words),fit=score,
               **shuffled_costs(dec,model,ALPH,reps))
    if truth:
        gold=[''.join(truth[w]) for w in test_words]
        pred=[''.join(key[i] for i in slots.get(w,())) for w in test_words]
        stats.update(test_plain_letters=sum(len(x) for x in gold),exact_unit_accuracy=sum(x==y for x,y in zip(gold,pred))/len(gold),
                correct_letters_same_length=sum(sum(a==b for a,b in zip(x,y)) for x,y in zip(gold,pred) if len(x)==len(y))/sum(len(x) for x in gold))
    return stats,{'state_keys':{s:{n:key[i] for i,n in enumerate(names) if g[i]==j} for j,s in enumerate(ST)}}
if __name__=='__main__':
    from argparse import ArgumentParser
    ap=ArgumentParser();ap.add_argument('--lang',default='la');ap.add_argument('--runs',type=int,default=5);ap.add_argument('--steps',type=int,default=70000);ap.add_argument('--reg',type=float,default=1.04);ap.add_argument('--mode',default='inventories,learned');ap.add_argument('--variants',default='positive,negative,manuscript,shuffled');ap.add_argument('--out',default='unknown');ap.add_argument('--source',default='ZL')
    a=ap.parse_args();l=a.lang;rows=list(read(a.source))
    enc,truth,tb=encrypted(rows,l,45619 if l=='la' else 63292)
    times=time();stats={};keys={}
    for mode in a.mode.split(','):
        for case in a.variants.split(','):
            label=mode+'_'+case;synthetic=case in ('positive','negative')
            data,solution=(enc,truth) if synthetic else (rows,None)
            stats[label],keys[label]=attack_many(data,l,mode,solution,a.runs,a.steps,reg=a.reg,shuffled=case in ('negative','shuffled'))
            print(round(time()-times,2),label,stats[label],flush=True)
            write(a.out+'_'+l+'.json',stats)
            write(a.out+'_keys_'+l+'.json',keys)


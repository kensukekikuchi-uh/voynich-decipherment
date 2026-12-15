"""Fixed-key stress test on Zandbergen M2 blocks and a separate lossy reduction.
Cross-original-word scores never include an entirely internal 4-gram.
Optimum n-gram scores and strings here are diagnostics, not translations.
"""
from m2 import *
from external import independent,ids
from homophone import encrypted,infer,ST
from contextlib import redirect_stdout
import sys
def evaluate(rows,models,reps=399):
    # Each entry has (EVA surface, output string, role, original word index).
    # No score inside an original word: only predict first decoded letter at a word boundary;
    # require three prior decoded letters on same line with no existing '?' interruption.
    labels=[];samples=[];sequences=[]
    for pg,idx,t,ws in rows:
        history=[];previous=None
        for raw,decoded,role,wordid in ws:
            if decoded=='?' or not decoded:history=[];previous=None;continue
            i=len(labels)
            labels.append((pg,raw,len(decoded),role));sequences.append(decoded)
            for off,c in enumerate(decoded):
                if len(history)>=3 and off==0 and previous!=wordid:
                    samples.append(history[-3:]+[(i,off)])
                history.append((i,off))
            previous=wordid
    n=len(labels);width=max(map(len,sequences));vals=np.zeros((n,width),np.int32)
    for i,s in enumerate(sequences):vals[i,:len(s)]=[ALPH.index(c)for c in s]
    i0,off=np.asarray(samples).transpose(2,1,0);seq=np.asarray(sequences)
    def get(ix):return vals[ix[i0],off]
    def score(t):
        a,b,c,d=t
        return np.asarray([[-m[2][b,c,d].mean(),-m[3][a,b,c,d].mean()] for m in models.values()])
    orig=get(np.arange(n));cost=score(orig)
    def shuffle(mode):
        rng=np.random.default_rng(803311)
        groups=C.defaultdict(list)
        for i,(pg,w,k,role) in enumerate(labels):
            v=(pg,k,role) if mode=='role' else (pg,k,role,w[0],w[-1])
            groups[v].append(i)
        concat=np.array(list(itertools.chain.from_iterable(groups.values())))
        base=np.repeat(np.arange(len(groups)),[len(v)for v in groups.values()]);inv=np.argsort(concat)
        samples=[];moved=[];changed=[]
        for _ in range(reps):
            idx=concat[np.argsort(base+rng.random(n))[inv]];x=get(idx)
            samples.append(score(x));moved.append(float(np.mean(seq[idx]!=seq)));changed.append(float(np.mean((x!=orig).any(axis=0))))
        avg=np.asarray(samples).mean(axis=0)
        p=(1+(np.asarray(samples)<=cost).sum(axis=0))/(reps+1)
        return dict(avg_output_moved=mean(moved),avg_4gram_changed=mean(changed),by_model={
            l:dict(bpc3=float(cost[i,0]),bpc4=float(cost[i,1]),gain3=float(avg[i,0]-cost[i,0]),
                   gain4=float(avg[i,1]-cost[i,1]),p3=float(p[i,0]),p4=float(p[i,1]))for i,l in enumerate(models)})
    return dict(test_reads=n,test_transitions=len(samples),reps=reps,role=shuffle('role'),edge=shuffle('edge'))
def verbose(base,ko,kq,l,models,positive=False):
    inp=expanded(base,ko,kq);answer=None
    if positive:
        # This tests recovery of a 23-symbol substitution and cross-word order estimator only.
        # Slice a disjoint source to exactly fit the leading rows' reduction-widths and retain EVA edge strata.
        f='nathist_book16'if l=='la' else 'divina_commedia'
        txt=norm(Path('input/examples/'+f+'.txt').read_text())[:51500]
        assert len(txt)==51500
        key=list(ALPH);random.Random(8818).shuffle(key);answer=''.join(key)
        digits=txt.translate(str.maketrans(answer,ALPH));pos=0;new=[]
        for pg,i,t,ws in inp:
            v=[]
            for w in ws:
                if w=='?':v.append('?');continue
                if pos+len(w)>len(digits):break
                v.append(digits[pos:pos+len(w)]);pos+=len(w)
            new.append((pg,i,t,v))
            if len(v)<len(ws) or pos>=len(digits):break
        inp=new
    a=nt(None,[' '.join(ws)for _,_,_,ws in phase(inp,'train')])
    b=nt(None,[' '.join(ws)for _,_,_,ws in phase(inp,'test')])
    lm0=lm(l);sol=solve(a,lm0,7792,10);best=max(sol)[1]
    pairs=[]
    for (_,k),(_,j) in itertools.combinations(sol,2):
        pairs.append(float(sum(n for x,y,n in zip(k,j,b[0])if x==y)/sum(b[0])))
    out=[]
    for (pg,i,t,ws),(_,_,_,raw) in zip(inp,base):
        if D[pg]['phase']!='test':continue
        decoded=[(w,s.translate(str.maketrans(ALPH,best)),'word',j) for j,(w,s)in enumerate(zip(raw,ws))]
        out.append((pg,i,t,decoded))
    z=dict(keep_o=ko,keep_q=kq,masked_words=sum(w=='?'for _,_,_,ws in inp for w in ws),slots=sum(len(s)for _,_,_,s in inp),selected_key=best,
           mean_pair_letter_agreement=mean(pairs),test_trigrams=int(b[2].sum()),train_bpc=cross(a,lm0,best)[2],test_bpc=cross(b,lm0,best)[2],
           association=evaluate(out,models))
    if positive:z.update(truth=answer,heldout_letter_accuracy=float(sum(n for x,y,n in zip(best,answer,b[0])if x==y)/sum(b[0])))
    return z
def block_hom(base,l,case,models):
    b=block_rows(base)
    if case=='positive':b,_,_=encrypted(b,l,45619 if l=='la' else 63292)
    slots,(g,names)=infer(phase(b,'train'));saved=json.loads(Path('m2_hom_keys_'+l+'.json').read_text())[case]['state_keys']
    key=''.join(saved[ST[j]][name]for j,name in zip(g,names))
    seq={w:''.join(key[i]for i in indexes)for w,indexes in slots.items()}
    out=[]
    for (pg,i,t,bs),(_,_,_,ws) in zip(b,base):
        if D[pg]['phase']!='test':continue
        positions=[('singleton' if len(blocks(w))==1 else 'start' if k==0 else 'end' if k+1==len(blocks(w))else 'middle',j)
                   for j,w in enumerate(ws) for k,_ in enumerate(blocks(w))]
        out.append((pg,i,t,[(s,seq.get(s,'?'),r,j)for s,(r,j)in zip(bs,positions)]))
    return evaluate(out,models)
if __name__=='__main__':
    base=manuscript();l=sys.argv[1]
    models={which:independent(which) for which in ids};out={}
    for case in ('M2','positive'):
        out[case]=block_hom(base,l,case,models)
        print(l,case,out[case]['edge']['by_model'][l],flush=True)
        write('m2_attack_'+l+'.json',out)
    for ko,kq,pos in [(1,1,True),(0,0,False),(0,1,False),(1,0,False),(1,1,False)]:
        case='verbose_positive' if pos else 'verbose_'+str(ko)+str(kq)
        z=verbose(base,ko,kq,l,models,pos);out[case]=z
        print(l,case,z.get('heldout_letter_accuracy'),z['mean_pair_letter_agreement'],z['test_bpc'],z['association']['edge']['by_model'][l],flush=True)
        write('m2_attack_'+l+'.json',out)


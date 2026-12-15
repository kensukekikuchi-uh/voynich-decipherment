"""Search a family of alternative label->herbal page identity rules.
No language or reading is built into this test. Labels are packed as in plant_bridge.
Train: Q15. Held-out comparison: Q19. Permutation null adjusts for *all* rules;
the test is exploratory since the present investigators have seen the dataset.
"""
from plant_bridge import *
import itertools
FLAGS=('kt','fp','bench','ch_sh','short_e','short_i','oa','lr')
SCOPE=('first','any','adjacent')
TRIM=('none','label','prose','both')
def rule(m):
    scope,c=divmod(m,4096)
    return dict(scope=SCOPE[scope],prefix_trim=TRIM[c//256%4],suffix_trim=TRIM[c//1024],
        folds=[k for j,k in enumerate(FLAGS) if c>>j&1])
def forms(w,islabel):
    # This implementation chooses trim BEFORE glyph normalization.
    w=pack(w)
    for pi,si in ((0,0),(1,0),(0,1),(1,1)):
        t=re.sub(r'^(?:qo|o|y)','',w) if pi else w
        if si:t=re.sub(r'(?:dy|am|om|y)$','',t)
        yield t
def setup(x):
    # Normalization is symmetric, except that trim may be one-sided.
    tr={}
    if x&4:tr.update(dict(K='k',T='t',P='p',F='f'))
    if x&2:tr.update(dict(p='k',f='t',P=('k' if x&4 else 'K'),F=('t' if x&4 else 'T')))
    if x&1:
        trans={'t':'k','T':'K'}
        tr={k:trans.get(v,v) for k,v in tr.items()};tr.update({k:v for k,v in trans.items() if k not in tr})
    if x&8:tr['S']='C'
    if x&64:tr['o']='a'
    if x&128:tr['l']='r'
    table=str.maketrans(tr)
    def run(w):
        a=w.translate(table)
        if x&16:a=re.sub('ee+','e',a)
        if x&32:a=re.sub('ii+','i',a)
        return a
    return run
def build(t='ZL3b-n'):
    meta,loc,para,labels=corpus(t)
    Q={15:[],19:[]}
    for i,p,idx,h,confidence in PAIRS:
        p='f'+p;h='f'+h
        ls=[''.join(loc[p,k][1]) for k in idx if loc[p,k][1]]
        if not ls:continue
        g=(meta[h].get('L','?'),meta[h].get('H','?'))
        Q[15 if i<68 else 19].append((i,p,h,g,ls))
    for q,rows in Q.items():
        n=len(rows);cells=defaultdict(int);xx=defaultdict(int)
        # For repeated pages, add all positive-control insertions to the same page, incl when used as a decoy.
        insert=defaultdict(set)
        for i,p,h,g,ls in rows:insert[h].add('qo'+ls[0]+'dy')
        lq=[[list(forms(w,True)) for w in ls] for i,p,h,g,ls in rows]
        for j,(_,_,h,_,_) in enumerate(rows):
            for w in para[h]:cells[w]|=1<<(n+j)
            cells[para[h][0]]|=1<<j
            for (p,ii),(rr,ws,_) in loc.items():
                if p==h and rr.startswith('P'):
                    for u,v in zip(ws,ws[1:]):cells[u+v]|=1<<(2*n+j)
            for w in insert[h]:xx[w]|=1<<(n+j)
        cwords=[(list(forms(w,False)),bits) for w,bits in cells.items()]
        xwords=[(list(forms(w,False)),bits) for w,bits in xx.items()]
        combs=[((k&1)+2*((k>>2)&1),((k>>1)&1)+2*((k>>3)&1)) for k in range(16)]
        A=np.zeros((12288,n,n),np.uint8)
        B=A.copy()
        for x in range(256):
            fn=setup(x)
            lsn=[[tuple(map(fn,wt)) for wt in word] for word in lq]
            for add,mask in ((False,A),(True,B)):
                inv=[defaultdict(int) for _ in range(4)]
                for wt,bits in (xwords if add else cwords):
                    for k,w in enumerate(wt):
                        w=fn(w)
                        if len(w)>=3:inv[k][w]|=bits
                for s,(k,l) in enumerate(combs):
                    for u,ls in enumerate(lsn):
                        for w in ls:
                            b=inv[l].get(w[k],0)
                            while b:
                                low=b&-b
                                mode,j=divmod(low.bit_length()-1,n)
                                mask[mode*4096+s*256+x,u,j]=1
                                b^=low
        B|=A
        yield q,rows,A,B
def test_q(a,rows,seed=408,ns=19999):
    rng=np.random.default_rng(seed)
    ng=np.array([':'.join(z[3]) for z in rows]);n=len(ng);m=len(a)
    p=np.tile(np.arange(n),(ns,1))
    ex=np.zeros(m);var=np.zeros(m);obs=a.trace(axis1=1,axis2=2).astype(float)
    cols=[]
    info={}
    for g in sorted(set(ng)):
        ids=np.flatnonzero(ng==g);k=len(ids);info[g]=k
        b=a[:,ids,:][:,:,ids].astype(float);ex+=b.sum((1,2))/k
        if k<=1:continue
        b=b-b.mean(1,keepdims=True)-b.mean(2,keepdims=True)+b.mean((1,2),keepdims=True)
        var+=(b*b).sum((1,2))/(k-1)
        p[:,ids]=ids[np.argsort(rng.random((ns,k)),axis=1)]
        cols.extend((u,v) for u in ids for v in ids)
    sd=np.sqrt(var)
    Z=np.divide(obs-ex,sd,out=np.zeros(m),where=sd>1.e-10)
    # Compress assignment patterns equivalent on all admissible permutations.
    u,v=map(np.asarray,zip(*cols));pat=a[:,u,v]
    raw,index,lookup=np.unique(np.packbits(pat,axis=1),axis=0,return_index=True,return_inverse=True)
    lookup=lookup.ravel()
    rand=(p[:,u]==v[None,:]).astype('float32')@pat[index].astype('float32').T
    zrand=np.divide(rand-ex[index]+a[index].trace(axis1=1,axis2=2)-
        pat[index][:,u==v].sum(1),sd[index],out=np.zeros(rand.shape),where=sd[index]>1.e-10)
    # Check centering and standardization against the analytic formulas.
    varying=sd[index]>1.e-10
    if varying.any():assert abs(zrand[:,varying].mean(0)).max()<.10
    return dict(n=n,m=m,z=Z,sd=sd,ex=ex,obs=obs,sim=zrand,idx=lookup,rows=rows,A=a,ng=ng,strata=info,unique=len(index))
def pick(z,sd):
    valid=np.flatnonzero((sd>1.e-10)&(z>=z[sd>1.e-10].max()-1.e-10))
    return int(min(valid,key=lambda i:(int(i%4096).bit_count(),int(i))))
def get(r,i):
    z=r['z'][i];d=r['sim'][:,r['idx'][i]]
    nullmax=r['sim'].max(1)
    p=lambda x: round(float((1+np.count_nonzero(x>=z-1.e-8))/(1+len(x))),6)
    return {'id':i,'rule':rule(i),'matches':int(r['obs'][i]),'expected':round(float(r['ex'][i]),5),
            'z':round(float(z),5),'p_one':p(d),'p_all_rules':p(nullmax),
            'fragment_id_hits':[int(r['rows'][j][0]) for j in np.flatnonzero(np.diag(r['A'][i]))]}
def report(a,b):
    best=pick(a['z'],a['sd']);bestb=pick(b['z'],b['sd'])
    sd=np.hypot(a['sd'],b['sd']);z=np.divide(a['z']*a['sd']+b['z']*b['sd'],sd,out=np.zeros(len(sd)),where=sd>1.e-10)
    imax=pick(z,sd)
    # Every candidate and every tie rule are included. Correlation across compatible
    # hypotheses preserved by reusing the same assignment in each random replicate.
    _,ix=np.unique(np.column_stack([a['idx'],b['idx']]),axis=0,return_index=True);ix=ix[sd[ix]>1.e-10]
    zmax=np.full(len(a['sim']),-np.inf)
    for start in range(0,len(ix),128):
        i=ix[start:start+128]
        pooled=(a['sim'][:,a['idx'][i]]*a['sd'][i]+b['sim'][:,b['idx'][i]]*b['sd'][i])/sd[i]
        zmax=np.maximum(zmax,pooled.max(axis=1))
    return dict(Q15_strata=a['strata'],Q19_strata=b['strata'],rules=a['m'],joint_variable_profiles=len(ix),
      Q15_selected=get(a,best),Q19_transfer=get(b,best),Q19_oracle=get(b,bestb),
      pooled_oracle={'id':imax,'rule':rule(imax),'n_hits':int(a['obs'][imax]+b['obs'][imax]),'expected':round(float(a['ex'][imax]+b['ex'][imax]),5),
      'z':round(float(z[imax]),5),'p_all_rules':float((1+np.count_nonzero(zmax>=z[imax]-1.e-8))/(len(zmax)+1)),
      'fragment_id_hits':get(a,imax)['fragment_id_hits']+get(b,imax)['fragment_id_hits']})
if __name__=='__main__':
    A={};B={}
    for q,rows,a,b in build():
        A[q]=test_q(a,rows,seed=70000+q)
        B[q]=test_q(b,rows,seed=70000+q)
    ans={'ZL3b-n':report(A[15],A[19]),'synthetic_add_qo_label_dy_as_a_single_word':report(B[15],B[19])}
    print(json.dumps(ans,indent=2));json.dump(ans,open(ROOT/'explore_forms.json','w'),indent=2)

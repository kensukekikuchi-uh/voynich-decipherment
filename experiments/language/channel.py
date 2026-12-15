"""Out of fold suffix-channel checks, see CHANNEL_PROTOCOL.md. No plaintext substitutions."""
from terminal_balance import *
from scipy.optimize import minimize,brentq
from scipy.special import softmax
MODELS=['identity','r','iin','shared_r_iin','any','free','tilt','constant']
IDX={'r':[1],'iin':[6],'shared_r_iin':[1,6],'any':list(range(1,7))}
def smooth(N,B,amount):
    return (N+amount*B)/(N.sum(-1,keepdims=True)+amount)
def prepare(t):
    a,keys=table(t,'panel');Y=a[:,1,:]
    V=rows(t);m=corpus(t)[0];K=len(Y)
    leaf=np.array([z[0] for z in keys]);fold=np.array([int(hashlib.sha256(('voynich.glyph.408.'+str(x)).encode()).hexdigest(),16)%5 for x in leaf])
    cats=np.array([m[k[1]].get('L','?')+k[2][-1] for k in keys])
    folds=[];oof=np.zeros(Y.shape,float)
    for f in range(5):
        use=np.flatnonzero(fold!=f);test=np.flatnonzero(fold==f)
        bybase=defaultdict(lambda:np.zeros(7));bygroup=defaultdict(lambda:np.zeros(7))
        g=np.full(7,.5)
        for z in V:
            if z[1]==f or z[8]:continue
            e=SUF.index(z[7]);bybase[z[6]][e]+=1;bygroup[z[5]+z[6][-1]][e]+=1;g[e]+=1
        g/=g.sum()
        Q=np.vstack([smooth(bygroup[cats[i]],g,10.) for i in range(K)])
        R=np.vstack([smooth(bybase[k[2]],Q[i],10.) for i,k in enumerate(keys)])
        p=smooth(a[:,0,:],R,4.)
        folds.append((use,test,p));oof[test]=p[test]
    return Y,leaf,cats,folds,oof
def glides(p,alpha):
    z=p.copy();z[:,1:]*=(1-alpha[None,:])
    z[:,0]+=p[:,1:]@alpha
    return z
def fit_channels(p,y,k):
    # Jeffreys-style pseudocount on each transition prevents infinities in sparse cells.
    if k in IDX:
        idx=IDX[k];u=p[:,idx].sum(1);nt=y[:,idx].sum();c=p[:,0]
        def der(a):return float(np.sum(y[:,0]*u/(c+a*u))-(nt+.5)/(1-a)+.5/a)
        v=brentq(der,1e-10,1-1e-10)
        al=np.zeros(6);al[np.asarray(idx)-1]=v
        return al
    if k=='free':
        def fg(a):
            c=p[:,0]+p[:,1:]@a
            nt=y[:,1:].sum(0)+.5
            F=y[:,0]@np.log(c)+nt@np.log(1-a)+.5*np.log(a).sum()
            grad=p[:,1:].T@(y[:,0]/c)-nt/(1-a)+.5/a
            return -F,-grad
        fit=minimize(fg,np.full(6,.2),method='L-BFGS-B',jac=True,bounds=[(1.e-8,1-1.e-8)]*6)
        assert fit.success
        return fit.x
    raise KeyError(k)
def predict(Y,cats,folds,modes=MODELS):
    out=np.zeros((len(Y),len(modes),7));params=defaultdict(list)
    for u,v,p in folds:
        y=Y[u];A=p[u]
        for j,k in enumerate(modes):
            if k=='identity':z=p[v]
            elif k in IDX or k=='free':
                a=fit_channels(A,y,k);z=glides(p[v],a);params[k].append(a)
            elif k=='tilt':
                logA=np.log(A);totals=y.sum(1,keepdims=True)
                def fg(a):
                    q=softmax(logA+a,axis=1)
                    return -np.sum(y*np.log(q))+.5*a@a,(q*totals-y).sum(0)+a
                fit=minimize(fg,np.zeros(7),jac=True,method='L-BFGS-B')
                assert fit.success
                z=softmax(np.log(p[v])+fit.x,axis=1)
            elif k=='constant':
                g=y.sum(0)+.5;g=g/g.sum()
                h={s:smooth(y[cats[u]==s].sum(0),g,10.) for s in set(cats)}
                z=np.vstack([h[cats[i]] for i in v])
            out[v,j,:]=z
    assert np.allclose(out.sum(2),1.)
    return out,{k:np.mean(a,axis=0).round(5).tolist() for k,a in params.items()}
def losses(Y,Q):
    full=-(Y[:,None,:]*np.log2(Q)).sum(2)
    b=Q[:,:,0];binary= -Y[:,0,None]*np.log2(b)-Y[:,1:].sum(1,keepdims=True)*np.log2(1-b)
    return full,binary
def analyze(t):
    Y,leaves,cats,folds,oof=prepare(t);p,params=predict(Y,cats,folds)
    full,binary=losses(Y,p)
    rng=np.random.default_rng(114083)
    L,ids=np.unique(leaves,return_inverse=True);k=len(L)
    draws=rng.multinomial(k,np.ones(k)/k,size=4999)
    counts=np.bincount(ids,weights=Y.sum(1))
    d={'N':int(Y.sum()),'leaves':k,'mean_alpha_r_l_s_n_in_iin':params}
    for name,B in (('seven',full),('binary',binary)):
        M=np.zeros((k,len(MODELS)));np.add.at(M,ids,B)
        diff=M-M[:,[MODELS.index('shared_r_iin')]]
        bootstrap=(draws@diff)/(draws@counts)[:,None]
        losses_={m:{'bits':float(B[:,j].sum()/Y.sum()),'delta_minus_shared':float(diff[:,j].sum()/Y.sum()),
            'leaf95_diff':np.quantile(bootstrap[:,j],[.025,.975]).round(5).tolist()} for j,m in enumerate(MODELS)}
        d[name]=losses_
        print(t,name,[(m,round(v['bits'],5),v['leaf95_diff']) for m,v in losses_.items()])
    if t=='ZL3b-n':
        modes=['r','iin','shared_r_iin'];d['control']={}
        for k in modes:
            alpha=np.zeros(6);alpha[np.asarray(IDX[k])-1]=.4
            Q=glides(oof,alpha);M=Counter()
            for h in range(100):
                fake=rng.multinomial(Y.sum(1),Q)
                pp,_=predict(fake,cats,folds,modes)
                b,_=losses(fake,pp);M[modes[np.argmin(b.sum(axis=0))]]+=1
            d['control'][k]=dict(M)
        print('synthetic',d['control'])
    return d
def main():
    result={t:analyze(t) for t in DIGEST}
    json.dump(result,open(ROOT/'channel.json','w'),indent=2,default=float)
if __name__=='__main__':main()

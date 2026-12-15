#!/usr/bin/env python3
"""Test whether horizontal q-context and dissimilar vertical starts are ONE rule.
All candidates are oX/qoX; all variables are from the known body or an earlier position.
Infer *spelling* only. Five-fold by physical leaf and leave-illustration-section-out.
Uses NumPy and a penalized logistic fit with exact body intercepts via a Schur complement."""
from q_context import *
def dat(ls,kt_only=False,index=None):
    rec=[]
    for a,l in zip(ls,ls[1:]):
        if not cross(a,l) or a.par or len(l.words)<2:continue
        for i in [0]+list(range(2,len(l.words)-1)):
            w=l.words[i]
            if not re.fullmatch('q?o.+',w) or l.seps[i]!='.' or i>=len(a.words)-1 or not a.words[i]:continue
            if not i and not a.words[-1]:continue
            if i and (not all(l.words[i-2:i+2]) or l.seps[i-2:i+1]!=('.','.','.')):continue
            body=canonical(w)
            if kt_only and body[1] not in 'kt':continue
            H=1 if (l.words[i-1] if i else a.words[-1]).endswith('y') else -1
            V={'o':1,'q':-1}.get(a.words[i][0],0)
            if index is not None:index.append((l.page,l.no,i))
            rec.append((l.folio,l.ill,l.hand,body,int(not i),H,V,int(w[0]=='q')))
    return np.array(rec,dtype=[('f','i4'),('sec','U2'),('hand','U2'),('body','U100'),('ini','i4'),('H','i4'),('V','i4'),('y','i4')])
def design(z):
    ini=z['ini'];H,V=z['H'],z['V']
    baseline=[np.ones(len(z)),ini];pen=[.1,.1]
    shape=np.array([w[1] if w[1] in 'ktlr' else '-' for w in z['body']])
    leng=np.array([min(len(w),7) for w in z['body']])
    for vec,p in [(z['hand'],2.),(shape,2.),(leng,3.)]:
        for u in np.unique(vec):
            a=(vec==u).astype(float)
            baseline.extend([a,a*ini]);pen.extend([p,p])
    key=np.unique(np.array([str(i)+':'+w for i,w in zip(ini,z['body'])]),return_inverse=True)[1]
    alt={'base':[],'same':[H,V],'one':[H*(1-ini)+V*ini],
         'switch':[H*(1-ini),V*ini],'free':[H*(1-ini),V*ini,H*ini,V*(1-ini)]}
    return {k:(np.array(baseline+v).T.astype(float),np.array(pen+[.5]*len(v)),key,len(v)) for k,v in alt.items()}
def fit(x,y,lam,g):
    k=x.shape[1];n=int(g.max()+1);b=np.zeros(k);r=np.zeros(n)
    def f(b,r):
        t=x@b+r[g];return np.sum(np.logaddexp(0,t)-y*t)+.5*(np.dot(b*lam,b)+4*r@r)
    for it in range(30):
        t=x@b+r[g];p=1/(1+np.exp(-t));w=p*(1-p)
        a=x.T@(w[:,None]*x)+np.diag(lam)
        c=np.bincount(g,w,minlength=n)+4.
        B=np.column_stack([np.bincount(g,x[:,j]*w,minlength=n) for j in range(k)])
        score=x.T@(y-p)-b*lam;res=np.bincount(g,y-p,minlength=n)-4.*r
        if max(np.abs(score).max(),np.abs(res).max())<1.e-6:break
        d=np.linalg.solve(a-B.T@(B/c[:,None]),score-B.T@(res/c))
        h=(res-B@d)/c
        alpha=1.;v=f(b,r)
        while alpha>1.e-4 and f(b+alpha*d,r+alpha*h)>v+1.e-9:alpha*=.5
        b+=d*alpha;r+=h*alpha
    else:raise RuntimeError('fit did not converge')
    return b,r
def predict(z,kind):
    folio=z['f'];sec=z['sec'];y=z['y'].astype(float);m=z['ini'].astype(bool)
    folds=folio%5 if kind=='leaf' else sec
    data=design(z);pred={k:np.full(len(z),np.nan) for k in data};weights={}
    for f in np.unique(folds):
        test=folds==f;train=~np.isin(folio,folio[test]);assert not np.any(train&test)
        weights[str(f)]={'train_n':int(train.sum()),'test_n':int(test.sum())}
        for k,(X,L,G,d) in data.items():
            b,r=fit(X[train],y[train],L,G[train])
            rr=np.zeros(G.max()+1);rr[:len(r)]=r
            pred[k][test]=X[test]@b+rr[G[test]]
            if d:weights[str(f)][k]=np.round(b[-d:],4).tolist()
    assert all(np.isfinite(v).all() for v in pred.values())
    loss={k:(np.logaddexp(0,v)-y*v)/np.log(2) for k,v in pred.items()}
    rng=np.random.default_rng(514876)
    def compare(u,v,idx):
        vals=loss[u][idx]-loss[v][idx];fs=folio[idx]
        parts=[[vals[fs==f].sum(),(fs==f).sum()] for f in np.unique(fs)]
        return {'gain':round(float(vals.mean()),6),'CI_leaf':boot(parts,rng)}
    def score(idx):
        out={'n':int(idx.sum()),'yes':int(y[idx].sum()),'leaves':len(np.unique(folio[idx]))}
        for k,a in pred.items():
            out[k]=dict(bits=round(float(loss[k][idx].mean()),6),accuracy=round(float(((a[idx]>0)==y[idx]).mean()),6))
        out['switch_vs_same']=compare('same','switch',idx)
        out['switch_vs_base']=compare('base','switch',idx)
        out['switch_vs_one']=compare('one','switch',idx)
        out['free_vs_switch']=compare('switch','free',idx)
        return out
    out={'coefficients':weights,'all':score(y>=0),'head':score(m),'inner':score(~m)}
    out['sections']={str(f):score(sec==f) for f in np.unique(sec)}
    out['strata']={}
    for f in np.unique(sec):
        for i,j in [('head',m),('inner',~m)]:
            w=j&(sec==f)
            if w.sum()>=30:out['strata'][f+'_'+i]=score(w)
    return out
def main():
    allres={}
    for tag in ['ZL','ZL_kt','IT','RF','VT']:
        z=dat(align(tag.split('_')[0]),tag.endswith('_kt'));r={}
        for kind in ['leaf','section']:
            a=predict(z,kind);r[kind]=a
            print(tag,kind,a['all'],flush=True)
            if tag=='ZL':
                for j in ['head','inner','coefficients']:print(j,a[j])
                for j,o in a['sections'].items():print(j,o['n'],o['switch_vs_same'],o['switch_vs_base'],o['free_vs_switch'])
        allres[tag]=r
        (HERE/'switch.json').write_text(json.dumps(allres,indent=2)+'\n')
if __name__=='__main__':main()

"""Does a non-terminal suffix propensity predict final m? ENDM_PROTOCOL.md."""
from plant_bridge import *
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from scipy.special import expit
SUF=['m','r','l','s','n','in','iin']
def rows(t):
    meta,loc,para,labels=corpus(t);out=[]
    for (pg,i),(r,ws,raw) in loc.items():
        if not r.startswith('P'):continue
        a=re.fullmatch(r'f(\d+)[rv].*',pg)
        if not a:continue
        leaf=int(a[1]);fold=int(hashlib.sha256(('voynich.glyph.408.'+str(leaf)).encode()).hexdigest(),16)%5
        b=re.sub(r'<[^>]*>','',raw.replace('<->','.')).replace('{','').replace('}','').replace("'",'')
        words=b.split('.')
        for j,w in enumerate(words):
            m=re.fullmatch('([a-z]*[ao])(m|r|l|s|n|in|iin)',w)
            if not m:continue
            base,tail=m.groups()
            out.append((leaf,fold,pg,i,meta[pg].get('I','?'),meta[pg].get('L','?'),base,tail,j==len(words)-1))
    return out
def holdout(allrows,target='m',mode='fold'):
    res=[];coefs=[];ns=[];tgt=SUF.index(target)
    full=[z for z in allrows if z[8] and (target=='m' or z[7]!='m')]
    a=4 if mode=='I' else 1
    groups=sorted(set(z[a] for z in full))
    for test in groups:
        s=defaultdict(Counter);pop={'a':Counter(),'o':Counter()}
        for z in allrows:
            if z[a]==test or z[8]:continue
            base,e=z[6:8];s[base][e]+=1;pop[base[-1]][e]+=1
        X=[];lab=[];idx=[]
        for z in full:
            base,e=z[6:8];q=base[-1];c=s[base];n=sum(c.values());n_all=sum(pop[q].values())
            probs=[(c[k]+5.*pop[q][k]/n_all)/(n+5.) for k in SUF]
            X.append([int(q=='o'),int(z[5]=='A'),int(z[5]=='B'),len(pack(base)),math.log1p(n)]+probs)
            lab.append(int(e==target));idx.append(z[a]==test)
        T=np.asarray(idx);Y=np.array(lab);X=np.array(X);U=~T
        std=StandardScaler().fit(X[U]);X=std.transform(X)
        pred=[];cc=[]
        for suffix in range(8):
            cols=list(range(6))
            if 0<suffix<7:cols+=[5+suffix]
            if suffix==7:cols+=list(range(6,12))
            model=LogisticRegression(C=1.,solver='lbfgs',max_iter=500,tol=1.e-9).fit(X[U][:,cols],Y[U])
            L=model.decision_function(X[T][:,cols]);bits=np.logaddexp(0.,L*(1-2*Y[T]))/np.log(2)
            pred.append(bits)
            if 0<suffix<7:cc.append(float(model.coef_[0,-1]))
        coefs.append(cc);ns.append(int(T.sum()))
        for z,bits in zip((z for z in full if z[a]==test),np.array(pred).T):res.append((z,bits))
    return res,np.array(coefs),ns
def summary(data,target='m',mode='fold'):
    predictions,coeffs,ns=holdout(data,target,mode)
    leaves=sorted(set(z[0] for z,bits in predictions))
    fit=np.array([b for z,b in predictions]);gain=fit[:,0:1]-fit[:,1:]
    rng=np.random.default_rng(408907);ids=np.array([leaves.index(z[0]) for z,bits in predictions]);B=4999
    total=np.zeros((len(leaves),7));np.add.at(total,ids,gain)
    size=np.bincount(ids)
    draw=rng.integers(0,len(leaves),size=(B,len(leaves)))
    bootstrap=total[draw].sum(1)/size[draw].sum(1)[:,None]
    fits={}
    for j,k in enumerate(SUF[1:]+['all']):
        fits[k]={'bits_gained':round(float(gain[:,j].mean()),7),
                 'p005_div7_lower':round(float(np.quantile(bootstrap[:,j],.05/7)),7),
                 'lo95':round(float(np.quantile(bootstrap[:,j],.025)),7),
                 'hi95':round(float(np.quantile(bootstrap[:,j],.975)),7)}
        if j<6:
            fits[k]['n_folds_beta_positive']=int((coeffs[:,j]>0).sum())
            fits[k]['mean_standardized_beta']=round(float(coeffs[:,j].mean()),5)
    observed=Counter(z[7] for z,bits in predictions)
    return {'fold_test_sizes':ns,'n_leaves':len(leaves),'n_selected':len(predictions),'n_target':observed[target],
            'target':target,'ending_counts':dict(observed),'base_logloss_bits':round(float(fit[:,0].mean()),7),'models':fits}
def main():
    result={}
    for t in DIGEST:
        data=rows(t);r={'real':summary(data)}
        if t=='ZL3b-n':
            for k in ('r','l','iin'):r['simulated_'+k]=summary(data,k)
            r['leave_section_out']=summary(data,mode='I')
        result[t]=r
        for k,d in r.items():
            print(t,k,d['n_selected'],d['n_target'],[(u,round(v['bits_gained'],5),round(v['p005_div7_lower'],5),v.get('n_folds_beta_positive')) for u,v in d['models'].items()])
    json.dump(result,open(ROOT/'end_m.json','w'),indent=2)
if __name__=='__main__':main()

"""QAP (page permutation), not independent-edge significance. See protocol-index.md."""
from pathlib import Path
import numpy as np,json,os
D=json.loads(Path('token_ids.json').read_text())
topics=json.loads(Path('topics.json').read_text())
obs=json.loads(Path('observations.json').read_text())
A=list(range(1,36));M=[x['A'] for x in topics]
Vlabels=[obs['V'][str(i)][2] for i in range(1,21) if i!=3]
rng=np.random.default_rng(4906428)
R=19999
def perm(groups):
    p=np.tile(np.arange(len(groups)),(R+1,1))
    for label in sorted(set(groups)):
        ids=[j for j,g in enumerate(groups) if g==label]
        if len(ids)>1:p[1:,ids]=rng.permuted(p[1:,ids],axis=1)
    return p
def shuffles(labels):return dict(free=perm(['']*len(labels)),GZ=perm(labels))
def cos(X):
    x=np.asarray(X,dtype=float);x/=np.maximum(1e-12,np.linalg.norm(x,axis=1)[:,None])
    return x@x.T
def features(tokens):
    n=len(tokens)
    F=np.zeros((n,max(max(t) for t in tokens)+1))
    for i,row in enumerate(tokens):F[i,row]=1
    F[:,0]=0
    df=F.sum(axis=0);k=(df>=2)&(2*df<=n)
    return cos(F[:,k]*np.log(n/df[k])[None,:]),int(k.sum())
def unit(a):
    b=a-a.mean(axis=-1,keepdims=True)
    return b/np.maximum(1.e-10,np.linalg.norm(b,axis=-1,keepdims=True))
def stats(a):
    actual=a[0];null=a[1:];ng=int((null>=actual-1.e-10).sum())
    return dict(observed=round(float(actual),6),p=round((1+ng)/(R+1),7),at_least=ng,
        mean=round(float(null.mean()),6),q95=round(float(np.quantile(null,.95)),6))
def sweep(S,ids_list,index,shuf,fix):
    n=len(S);i,j=np.triu_indices(n,k=1)
    rr={}
    X=[]
    for ids in ids_list:
        z=np.asarray(ids)-1;X.append(index[z[i],z[j]])
    X=unit(np.asarray(X))
    for label,p in shuf.items():
        result=np.empty((len(p),len(X)))
        for chunk in range(0,len(p),1000):
            x=p[chunk:chunk+1000]
            result[chunk:chunk+len(x),:]=unit(S[x[:,i],x[:,j]])@X.T
        rr[label]={'fixed':stats(result[:,fix]),'max':stats(result.max(axis=-1))}
    return dict(all_r=result[0].round(6).tolist(),best_start_1=int(result[0].argmax()+1),fixed_start_1=fix+1,tests=rr)
def direct(B,L,stems,shuf):
    T=np.array([[i in D['edition']['stem_presence'][t] for t in stems] for i in L],dtype='i')
    x=B[np.array(L)-1,:].astype('i');s=T@x.T
    return dict(total_links=int(x.sum()),**{g:stats(s[p,np.arange(len(L))].sum(axis=1)) for g,p in shuf.items()})
def read_index(incl):
    rows=[s.split() for s in Path('index.txt').read_text().splitlines() if s and not s.startswith('#')]
    ix={s[1].strip('?'):set(map(int,s[2:])) for s in rows if incl or not s[1].endswith('?')}
    assert all(1<=k<=35 for s in ix.values() for k in s)
    return np.array([[i in s for s in ix.values()] for i in A]),list(ix)
def windows(q):return [q[j:j+19] for j in range(len(q)-18)]
def tests():
    data=dict(replicates=R)
    Vshuf=shuffles(Vlabels)
    assert list(D['ZL']['exact'])==['f'+obs['V'][str(i)][1][1:-4] for i in range(1,21) if i!=3]
    for q in [False,True]:
        B,stems=read_index(q);idx=cos(B)
        z=dict(terms=len(stems),links=int(B.sum()),control={},target={})
        data['provisional' if q else 'main']=z
        for nm,ids in [('all',list(map(int,D['edition']['exact']))),('chosen',list(range(10,29)))]:
            shuf=shuffles([obs['A'][str(i)][2] for i in ids])
            ctrl={'chapter_ids':ids,'stem_hits':direct(B,ids,stems,shuf)}
            for typ in ['exact','prefix3']:
                s,n=features([D['edition'][typ][str(i)] for i in ids])
                ctrl[typ]=dict(retained=n,**sweep(s,[ids],idx,shuf,0))
            z['control'][nm]=ctrl
        for src in (['ZL'] if q else ['ZL','ZL_split','IT','VT','RF']):
            out={}
            for typ in ['exact','prefix3']:
                s,n=features(list(D[src][typ].values()))
                out[typ]=dict(retained=n,A=sweep(s,windows(A),idx,Vshuf,9),M=sweep(s,windows(M),idx,Vshuf,7))
            z['target'][src]=out
        print('index',z['terms'],z['links'])
        for name,d in z['control'].items():
            print(name,'stems',d['stem_hits'])
            for typ in ['exact','prefix3']:print(name,typ,d[typ]['tests']['free']['max'],d[typ]['tests']['GZ']['max']['p'])
        for src,ds in z['target'].items():
            for typ,e in ds.items():
                for letter in ['A','M']:
                    f=e[letter];print(src,typ,letter,'start',f['best_start_1'],[(a,f['tests']['free'][a]['observed'],f['tests']['free'][a]['p'],f['tests']['GZ'][a]['p']) for a in ['fixed','max']])
    return data
if __name__=='__main__':
    out=tests()
    Path('symptoms.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')


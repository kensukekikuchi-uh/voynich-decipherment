#!/usr/bin/env python3
"""Post-PLAN B diagnostics. Same target chosen by picture; test dependence on direction."""
from pairs import *
def orderrank(M):
    m=np.array(M);n=len(m);s=m.diagonal().mean()
    v=np.array([m[np.arange(n),r].mean() for r in itertools.permutations(range(n))])
    return dict(mean=rnd(s),alternative_nonmatching=rnd((m.sum()-n*s)/(n*(n-1))),
                rank=1+int((v>s+1e-12).sum()),ties=int((np.abs(v-s)<=1e-12).sum()),
                p=rnd((v>=s-1e-12).mean()),n=len(v))
def diagnose(path,n):
    rows=cleanwords(path)
    words={pg:[w for j in sorted(x) for w in x[j][0]] for pg,x in rows.items()}
    tr=[txt for pg,txt in words.items() if LOOKUP.get(pg)!=13 and txt]
    counts=co.Counter(w for text in tr for w in set(text))
    def weight(x):return {k:v*(1+math.log((1+len(tr))/(1+counts.get(k,0)))) for k,v in co.Counter(x).items()}
    L,R=zip(*make_pairs()[13])
    def vec(x,y):
        return {name:np.asarray([similarity(weight(fn(words[p])),weight(gn(words[q]))) for p,q in zip(x,y)])
                for name,fn,gn in [('LF',lambda a:a[-n:],lambda a:a[:n]),('FL',lambda a:a[:n],lambda a:a[-n:]),
                                   ('FF',lambda a:a[:n],lambda a:a[:n]),('LL',lambda a:a[-n:],lambda a:a[-n:]),
                                   ('whole',lambda a:a,lambda a:a)]}
    a,b=zip(*itertools.product(L,R))
    X=vec(a,b);Y=vec(['f78v'],['f79r'])
    for S in X,Y:S['direction']=S['LF']-(S['FL']+S['FF']+S['LL'])/3
    out={}
    for name,u in X.items():
        m=u.reshape(5,5);x=m[3,:];s=m[3,3]
        out[name]=dict(spout=rnd(s),spout_rank=1+int((x>s+1e-12).sum()),spout_ties=int((np.abs(x-s)<=1e-12).sum()),
                       current_facing=rnd(Y[name][0]),all5=orderrank(m),scores=m.round(7).tolist(),
                       omit_one={L[i]:orderrank(np.delete(np.delete(m,i,0),i,1)) for i in range(5)})
    z=transitions(path,n)
    assert out['LF']['scores']==z['scores'] and out['LF']['all5']['rank']==z['permutation_rank']
    return out
def main():
    d={tag:{n:diagnose(transfile(tag),n) for n in [40,20,80]} for tag in FILES}
    (ROOT/'direction.json').write_text(json.dumps(d,indent=1,allow_nan=False)+'\n')
    for tag,g in d.items():
        for n,row in g.items():print(tag,n,' | '.join(f"{k}:{v['spout_rank']}/5,{v['all5']['rank']}/120" for k,v in row.items()))
if __name__=='__main__':main()


"""Postcheck: recoverability in presently bound whole-face packets; variants and minimum changes."""
from stress import *

def boundaries(cat,n):
    return {'lf':[4,5],'lc':[2,4],'lines':[6,5],'hexham':[3,3,2],'pepys':[4,4,5]}[cat]
def fronts(b,rank,cat):
    chunks=[tuple(rank[x]for x in g if x in rank)for g in b.values()]
    lens=boundaries(cat,len(chunks));assert len(chunks)==sum(lens)
    sub=[];i=0
    for m in lens:sub.append(chunks[i:i+m]);i+=m
    return sub
def whole_score(a,b,cat):
    rank=train(a);d=Counter({0:1});parts=[];t=n=0
    for grp in fronts(b,rank,cat):
        z,w,h=packet_compare(grp);t+=z;n+=w
        parts.append([len(grp),(w+z)//2,w])
        d=cv(d,h)
    return dict(wins=(n+t)//2,pairs=n,net=t,rate=round(.5+t/(2*n),7)if n else None,parts=parts,**pval(t,d))
def ideal(g,t,cat,seed=81885,K=4000):
    rng=random.Random(seed)
    a,b,size=t[cat];counts=Counter();passed=0
    allsym=sorted(set(flat(a)+flat(b))-{None})
    for i in range(K):
        x=allsym.copy();rng.shuffle(x);alpha={k:j for j,k in enumerate(x)}
        if cat=='lines':
            ar=sortfill(g[cat],alpha)
            aa={k:ar[k]for k in a};bb={k:ar[k]for k in b}
        else:aa=sortfill(a,alpha);bb=sortfill(b,alpha)
        rank=train(aa);u=v=1;inform=0
        for s in fronts(bb,rank,cat):
            f,d=perf(s);u*=f;v*=d;inform+=f<d
        passed+=u/v<.05/3
        counts[inform]+=1
    return dict(K=K,seed=seed,passed=passed,informative={str(k):v for k,v in sorted(counts.items())})
def localcost(seq,r):
    q=[x for x in seq if x is not None];n=len(q)
    if not n:return [0]
    value=[[0]*(n+1)for _ in range(n)]
    for i in range(n):
        f=Counter()
        for j in range(i,n):
            f[q[j]]+=1;value[i][j+1]=sum(sorted(f.values(),reverse=True)[:r])
    # Store maximum retained prefix with at most k segments.
    prev=[0]*(n+1);cost=[]
    for k in range(1,n+1):
        opt=[0]+[max(prev[i]+value[i][b]for i in range(b)) for b in range(1,n+1)]
        cost.append(n-opt[n]);prev=opt
        if cost[-1]==0:break
    assert len(cost)==segments(q,r)
    return cost
def cost(g,r):
    n=sum(x is not None for x in flat(g));a=[0]
    for seq in g.values():
        b=localcost(seq,r)
        w=[n+1]*(len(a)+len(b)-1)
        for i,q in enumerate(a):
            for j,t in enumerate(b):w[i+j]=min(w[i+j],q+t)
        a=w
    assert a[-1]==0 and all(x>=y for x,y in zip(a,a[1:]))
    return dict(N=n,strict_min=len(a),min_drops=a[min(25,len(a)-1)],groups_at_10pct=1+next(i for i,z in enumerate(a)if z*10<=n))
def allcost(g):
    a={str(r):cost(g,r)for r in (1,2,3)}
    assert a['1']['min_drops']==mindrop(g)
    return a
def wholerun():
    x=read('initials.json');d=datafields(x);out={'reference':{k:whole_score(d['glasgow'],d[k],k)for k in ['hexham','pepys']}}
    allg={}
    for s in x['v']:
        g,t=setups(s,x);allg[s]=g
        out[s]={k:whole_score(t[k][0],t[k][1],k)for k in ['lf','lc','lines']}
        if s in ('ZL','RF'):out[s]['power']={k:ideal(g,t,k)for k in ['lf','lc','lines']}
        out[s]['variants']={k:allcost(g[k])for k in ('lf_15','lf_19','lc_15','lc_19','lines')}
    out['joint']={}
    for k in ('lf_15','lf_19','lc_15','lc_19','lines'):
        g={p:[row[0]if len(set(row))==1 else None for row in zip(*[z[k][p]for z in allg.values()])]for p in allg['ZL'][k]}
        out['joint'][k]=allcost(g)
    return out
if __name__=='__main__':
    z=wholerun();(B/'whole.json').write_text(json.dumps(z,indent=1)+'\n')
    print(z['reference'])
    for s in ['ZL','RF','IT','VT']:
        print(s,{k:[w['wins'],w['pairs'],w['p']]for k,w in z[s].items()if k in ('lf','lc','lines')})
        if 'power'in z[s]:print({k:v['passed']for k,v in z[s]['power'].items()})
    for k in ('lines','lf_19'):print(k,z['ZL']['variants'][k],z['joint'][k])

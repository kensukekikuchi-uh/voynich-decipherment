"""Independent brute-force guard on small instances and manufactured rows."""
from audit import verify
from proof import lower,upper,colourproof,em
from grid import SIGNS,target_lists,export
from bound import lp
from suggest import search
from recover import listed,encode,join
from random import Random
from collections import Counter,defaultdict
from itertools import product
def brute(rows,free,K):
    allchoices=[]
    for s,j,a,w in rows:
        opts=[None]
        for t in ([w]+([w[1:]]if free and w[:1]=='o'else [])):
            opts.extend((t[:h],t[h:])for h in range(1,len(t)))
        allchoices.append(opts)
    best=len(rows)
    for config in product(*allchoices):
        e=config.count(None)
        if e>=best:continue
        seen=defaultdict(set)
        for (_,_,a,_),k in zip(rows,config):
            if k is None:continue
            for r in (0,1):seen[r,a[r]].add(k[r])
        if all(len(z)<=K for z in seen.values()):best=e
    return best
def main():
    r=Random(9913);score=Counter();ciphers={}
    for i in range(36):
        rows=[('x',j,r.choice(['aa','aa','ab','ba']),r.choice(('a','b','oa','oo','ab','aa','ob','ba','oab','oaa','obb','baa','aoa','bba','aob','ooba','baoo')))for j in range(r.randrange(3,7))]
        for free in [False,True]:
            for K in [1,2]:
                exact=brute(rows,free,K)
                q=verify(rows,lp(rows,free,K),free,K)
                assert q['lower']<=exact
                sg=search(rows,free,exact,K)
                assert lower(rows,sg,free,K)[0]==exact
                score['cases']+=1;score['pre_tight']+=int(q['lower']==exact);score['post_tight']+=1
                score['positive_minimum']+=int(exact>0)
    for idx,(k,M)in enumerate(target_lists()[0].items()):
        C=encode(M,260000+1000*idx,0)
        rows=listed(join(C),M,SIGNS)
        witness=[(s,j+1,*C[s][j])for s,j,a,w in rows]
        for kind in ['literal','freeo']:assert upper(rows,witness,kind)==0
        for _,_,a,w in rows:assert em(w)
        ciphers[k]=len(witness)
    export(dict(exact_brute=score,planted_all_rows=ciphers),'toys.json')
    print(dict(score),ciphers)
if __name__=='__main__':main()

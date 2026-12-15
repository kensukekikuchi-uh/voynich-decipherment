"""Deterministic-decoder consequences; includes unaligned, fixed-mask and aligned bounds."""
from donors import *
from itertools import accumulate,zip_longest
class Layout:
    """Data flow consumes one reference token even if the ciphertext slot is hidden."""
    def __init__(self,lines):
        self.cells=[];self.idx=[];self.nA=0;self.prefix=0;self.obs=[];self.rows=[];self.endpoints=[]
        passed=False
        for l in lines:
            train=lower(l)
            if not train:passed=True
            else:assert not passed
            j=len(self.obs);adj=[]
            for i,c in enumerate(l.words):
                if c:
                    if i and l.words[i-1]and l.marks[i-1]=='.':adj.append(len(self.obs))
                    self.idx.append(self.prefix);self.obs.append(c)
                    if train:self.nA+=1
                self.prefix+=1
            self.cells.append((j,len(self.obs),adj,train))
            self.rows.append((l.page,l.no))
        self.n=len(self.obs)
        assert 0<self.nA<self.n
    def project(self,ref,start):
        assert start>=0 and start+self.prefix<=len(ref)
        return [ref[start+i]for i in self.idx]
def packed(counter):
    high=max(counter.values());freq=Counter(counter.values());out=[0]*(high+1)
    for n,mul in freq.items():
        for j in range(2,n+1):out[j]+=mul*(n//j)
    return out
def features(frame,t):
    A=Counter(t[:frame.nA]);B=Counter(t[frame.nA:]);c=A+B
    rows=[];interior=[]
    a=b=raw=0;la=lb=0
    for l,r,edges,tr in frame.cells:
        n=0;used=-2
        for i in edges:
            if t[i-1]==t[i]:
                raw+=1
                if i-1!=used:used=i;n+=1
        rows.append(n)
        pool=set();m=0
        for x in t[l:r]:
            if x in pool:pool.remove(x);m+=1
            else:pool.add(x)
        interior.append(m)
        if tr:a+=n;la+=m
        else:b+=n;lb+=m
    fmt=dict(n=len(t),nA=frame.nA,nB=len(t)-frame.nA,types=len(c),adj=a+b,adjA=a,adjB=b,
             raw_adjacencies=raw,n_possible=sum(len(e)for i,j,e,h in frame.cells),
             line=la+lb,lineA=la,lineB=lb,cross=sum((A&B).values()),
             B_seen=sum(n for k,n in B.items()if k in A))
    return fmt,rows,interior,sorted(c.values(),reverse=True),packed(c)
def bound(C,P):
    v,r,l,rank,pack=C;w,s,k,rank2,pack2=P
    delta=0;peak=0
    for a,b in zip_longest(rank,rank2,fillvalue=0):
        delta+=a-b;peak=max(peak,delta)
    assert delta==0
    floor=max([0]+[a-b for a,b in zip_longest(pack,pack2,fillvalue=0)])
    score={q:max(0,v[q]-w[q])for q in ('adj','line','cross','adjA','adjB')}
    score.update(rank=peak,packing=floor,types=max(0,w['types']-v['types']))
    score['bag_lower']=max(score[j]for j in('rank','packing','types'))
    score['pooled_lower']=max(score['adj'],score['line'],score['cross'],score['bag_lower'])
    score['same_lines_adj']=sum(max(0,a-b)for a,b in zip(r,s))
    score['same_lines']=sum(max(0,a-b)for a,b in zip(l,k))
    score['max_lower']=max(score.values())
    return score
def alignment(nA,c,p):
    # Net error count for a forced ordered plaintext. Do not export a pseudo-key.
    train=defaultdict(dict);alljoint=defaultdict(dict)
    for i,(x,y)in enumerate(zip(c,p)):
        d=alljoint[x];d[y]=d.get(y,0)+1
        if i<nA:
            z=train[x];z[y]=z.get(y,0)+1
    key={k:(next(iter(v))if len(v)==1 else min(v,key=lambda a:(-v[a],a)))for k,v in train.items()}
    ok=known=0
    for i in range(nA,len(c)):
        if c[i]in key:known+=1;ok+=int(key[c[i]]==p[i])
    optimum=len(c)-sum(max(v.values())for v in alljoint.values())
    return dict(aligned_min=optimum,train_min=nA-sum(max(v.values())for v in train.values()),
        collision_types=sum(len(v)>1 for v in alljoint.values()),context_max=max(len(v)for v in alljoint.values()),
        heldout_known=known,heldout_correct=ok)
def trial(frame,c,p,cf=None,pf=None):
    C=cf if cf is not None else features(frame,c)
    P=pf if pf is not None else features(frame,p)
    l=bound(C,P);z=alignment(frame.nA,c,p)
    assert l['max_lower']<=z['aligned_min']and z['heldout_known']==C[0]['B_seen']
    assert z['heldout_correct']<=z['heldout_known']<=C[0]['nB']
    return dict(bound=l,paired=z,donor=P[0])


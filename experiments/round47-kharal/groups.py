"""Required positional equalities, independent of what the words mean."""
from common import *
from itertools import permutations,product
import numpy as np
from dataclasses import dataclass

@dataclass(frozen=True)
class W:
    edition:str
    extent:str
    text:tuple
    reverse:bool=False
    def show(self):return [self.edition,self.extent,"reverse"if self.reverse else "forward",' '.join(self.text)]
def label(piece):return "%s:%d"%piece[:2]
def windows(v,seq):
    for i in range(6,len(seq)):
        yield W(v,label(seq[i-6])+'..'+ label(seq[i]),tuple(x[-1]for x in seq[i-6:i+1]))
def broad(v,rec):
    # enumerate from every comma/mandatory break. Keep position derivations,
    # even for duplicate word windows. Reversing each window is equivalent to
    # reversing the stream of selected words, not reversing letters.
    pieces=[] # comma on the RIGHT allows a merge
    for loc,k,r in rec:
        parts=re.split(r'([.,|])',r)+['']
        pp=[(x,y) for x,y in zip(parts[::2],parts[1::2],strict=True)if x]
        assert pp and pp[-1][1]!=','
        for j,(x,sep) in enumerate(pp,1):pieces.append((loc,j,sep==',',x))
    def ext(st,i,xs):
        w=''
        for t in range(i,len(pieces)):
            w+=pieces[t][-1]
            nx=xs+(w,)
            if len(nx)==7:
                yield W(v,label(pieces[st])+'..'+label(pieces[t]),nx)
            elif t+1<len(pieces):yield from ext(st,t+1,nx)
            if not pieces[t][2]:break
    return list(chain.from_iterable(ext(i,i,())for i in range(len(pieces))))
def rev(w):return W(w.edition,w.extent,w.text[::-1],True)
def literal(gr,v,join):
    t=source()
    targets=[tuple(t[i-1]for i in vec)for vec in ids]
    out={}
    for f,rr in gr.items():
        allrows=list(sentences(rr,join));seq=list(chain.from_iterable(allrows))
        words=[x[-1]for x in seq]
        hits=[(j+1,w.extent)for w in windows(v,seq)for j,tgt in enumerate(targets)if w.text==tgt]
        rowsok=[(j+1,row[0][0])for row in allrows for j,tgt in enumerate(targets)if tuple(x[-1]for x in row)==tgt]
        # Nonalphabetic syntax (incl. alternatives) retained; raw substrings
        # inside a grouped spelling are distinguished from exact groups.
        out[f]=dict(n=len(words),nRows=len(rr),kinds=Counter(r[1]for r in rr),sequenced=hits,wholeRow=rowsok,
                    groups=[sum(w==s for w in words)for s in t],fragments=[sum(s in w for w in words)for s in t],
                    panels=sorted({a.split('.')[0]for a,b,c in rr}))
    return dict(wordOrder=t, nFaces=len(out), n=sum(x["n"]for x in out.values()),
         allHits={f:x["sequenced"]for f,x in out.items() if x["sequenced"]},
         wholeRows={f:x["wholeRow"]for f,x in out.items() if x["wholeRow"]},
         groups=[sum(x["groups"][i]for x in out.values())for i in range(len(t))],
         fragments=[sum(x["fragments"][i]for x in out.values())for i in range(len(t))],
         named={f:out[f]for f in faces+['f67r']})

def score(ls,wild=False,details=False):
    vocab={}
    def encode(w):return 0 if wild and not simple(w)else vocab.setdefault(w,len(vocab)+1)
    a,b,c=[np.array([[encode(x)for x in w.text]for w in seq],dtype=np.int32)for seq in ls]
    def diff(x,y):
        x=x[:,None]
        return ((x!=0)&(y!=0)&(x!=y)).astype('uint8')
    ac=[diff(a[:,i],c[:,k])for i,k in [(3,0),(0,1),(2,4),(6,5),(4,6)]]
    bc=[diff(b[:,i],c[:,k])for i,k in [(3,2),(5,3),(2,5),(4,6)]]
    ab=[diff(a[:,6],b[:,2]),diff(a[:,4],b[:,4])]
    # transparent independent necessary comparison per linked pair of windows
    pairs={}
    for tag,m in [('AB',ab),('AC',ac),('BC',bc)]:
        mn=sum(m)
        pairs[tag]={'perfect':int(np.sum(mn==0)),'bestScore':len(m)-int(mn.min()),'compared':mn.size}
    # project away the triple slots separately, then charge 2 only if three known distinct
    ap=sum(ac[:3]).T; bp=sum(bc[:2]).T
    best=10; tied=0; chosen=None; hist=Counter()
    for k in range(len(c)):
        cost=ap[k,:,None]+bp[k,:]
        for j in (0,1):
            x=ac[3+j][:,k,None];y=bc[2+j][:,k];z=ab[j]
            cost+=(x|y|z)+(x&y&z)
        low=int(cost.min())
        if details:
            for delta,num in enumerate(np.bincount(cost.ravel(),minlength=10)):hist[9-delta]+=int(num)
        if low>best:continue
        if low<best:
            tied=0
            best=low
            i,j=map(int,np.unravel_index(cost.argmin(),cost.shape));chosen=[i,j,k]
        tied+=int(np.count_nonzero(cost==low))
    exam=[ls[l][idx] for l,idx in enumerate(chosen)]
    assert brute(exam,wild)==9-best
    n=[len(x)for x in ls]
    if details:assert sum(hist.values())==mathprod(n)
    return dict(windows=n,compared=mathprod(n),bestScore=9-best,minChanges=best,perfect=(tied if not best else 0),
                bestCount=tied,pairs=pairs,witness=[w.show()for w in exam],histogramByScore=hist)
def mathprod(n):return int(n[0]*n[1]*n[2])
def brute(combo,wild):
    group=defaultdict(Counter)
    for codes,w in zip(ids,combo,strict=True):
        for j,s in zip(codes,w.text,strict=True):
            if not wild or simple(s):group[j][s]+=1
    return 9-sum(sum(c.values())-max(c.values())for c in group.values())
def exact_orders(ls):
    # Group by sorted C multisets.  All 7! orders are thereby counted;
    # repeated letters/words do not imply a unique permutation.
    a,b,c=ls;ci=defaultdict(Counter)
    for z in c:ci[tuple(sorted(z.text))][z.text]+=1
    ab=matches=ncompat=0;order=Counter()
    for xw,yw in product(a,b):
        x=xw.text;y=yw.text
        if x[6]!=y[2] or x[4]!=y[4]:continue
        ab+=1
        pred=(x[3],x[0],y[3],y[5],x[2],x[6],x[4])
        cs=ci.get(tuple(sorted(pred)))
        if not cs:continue
        ncompat+=1
        for actual,count in cs.items():
            matches+=count
            for p in permutations(range(7)):
                if tuple(pred[i]for i in p)==actual:order[''.join(str(i+1)for i in p)]+=count
    return dict(consistentAB=ab,consistentABwithAtLeastOnePermutation=ncompat,multisetABC=matches,
                ordersPassing=len(order),totalOrders=5040,trueOrderCount=order['1234567'],alignmentsByOrder=order)
def plant(gr,v):
    # first twelve distinct clean groups in the earliest face unique to A
    streams0=[streams(gr[f])for f in faces]
    other={r[2]for seq in streams0[1:]for r in seq}
    names=list(dict.fromkeys(x[-1]for x in streams0[0]if simple(x[-1])and x[-1] not in other and len(x[-1])>=3))[:12]
    assert len(names)==12
    pick=[]
    for r,s in zip(ids,streams0):
        base=next(i for i in range(len(s)-6) if s[i][0]==s[i+6][0])
        for k,key in enumerate(r):
            loc,j,_=s[base+k]
            s[base+k]=(loc,j,names[key-1])
        pick.append(base)
    w=[list(windows(v,s))for s in streams0]
    probe=[s[i]for i,s in zip(pick,w)]
    assert brute(probe,False)==9
    report=score(w,details=True)
    assert report['perfect']>=1
    ctl=exact_orders(w);assert ctl['trueOrderCount']==report['perfect']
    return dict(seed=names,locations=[x.show()for x in probe],groups=report,orders=ctl)
def selftest():
    def make(x):return W('x','x',tuple(x))
    lines=[make(''.join(chr(96+i)for i in r))for r in ids]
    assert score([[w]for w in lines])['bestScore']==9
    corr=[lines[0],make(lines[1].text[:2]+('r',)+lines[1].text[3:]),make(lines[2].text[:5]+('x',)+lines[2].text[6:])]
    assert score([[w]for w in corr])['bestScore']==7
    assert score([[w]for w in corr],True)['bestScore']==7
    rng=np.random.default_rng(2447)
    for _ in range(15):
        sample=[[make(rng.choice(list('ab?d'),size=7))for i in range(j)]for j in [3,4,5]]
        for wild in (False,True):
            hist=Counter(brute(c,wild)for c in product(*sample))
            s=score(sample,wild,True)
            assert Counter(s['histogramByScore'])==hist
            assert (s['bestScore'],s['bestCount'])==(max(hist),hist[max(hist)])
    # Any omissions/repetitions in the multiset trick are detectable in toys
    zs=[[make("aaaaaaa")],[make("aaaaaaa")],[make("aaaaaaa")]]
    assert exact_orders(zs)['ordersPassing']==5040
    assert exact_orders([[x]for x in lines])['ordersPassing']==1
    # Any-comma local DP vs all-sequence enumeration on a toy with four options
    t='a,b,c.d,e.f.g.h.i,j'
    seq=broad('',[('q','X',t)])
    universe=set()
    for pattern in product(['','.'],repeat=4):
        it=iter(pattern)
        ss=''.join(next(it)if c==','else c for c in t)
        universe.update(x.text for x in windows('',streams([('q','X',ss)])))
    assert universe=={x.text for x in seq}
    return dict(toyCounts='30 x 60 triples enumerated independently, true and corrupted triply repeated ID, all-equal and distinct shuffles, four binary commas')
def main():
    verify();checks=selftest()
    ge={v:rows(v)for v in editions}
    out={};lit={}
    for v,gr in ge.items():
        for join in (False,True):
            k=v+('/join'if join else '/split')
            lit[k]=literal(gr,v,join)
            for mode in ['line','face']:
                ls=[list(chain.from_iterable(windows(v,row)for row in sentences(gr[f],join)))if mode=='line'
                    else list(windows(v,streams(gr[f],join))) for f in faces]
                s=score(ls,False,True);s['orders']=exact_orders(ls)
                assert s['orders']['trueOrderCount']==s['perfect']
                out[k+'/'+mode]=s
                print(k,mode,s['windows'],s['bestScore'],s['bestCount'],[p['perfect']for p in s['pairs'].values()],s['orders']['ordersPassing'],flush=True)
    broadLS=[[w for v,gr in ge.items()for w in broad(v,gr[f])] for f in faces]
    for revFlag in [False,True]:
        ls=[s+list(map(rev,s))for s in broadLS]if revFlag else broadLS
        # collapsing identical possibilities does not change capability; no dedup for alignment counts
        s=score(ls,True,False)
        out['broad/reversals'if revFlag else 'broad/forward']=s
        print('broad',revFlag,s,flush=True)
    checks.update({v:plant(gr,v)for v,gr in ge.items()})
    store('controls.json',checks);store('literals.json',lit);store('groups.json',out)
if __name__=='__main__':main()

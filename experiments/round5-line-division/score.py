"""Conditional associations for pre-registered seam pairings. No linguistic decoding."""
import math,itertools
from textprep import *
from fractions import Fraction
import numpy as np

def blocks(seams):
    d=defaultdict(list)
    for s in seams:d[s.context()].append(s)
    return sorted(d.items())
def polyprod(a,b):
    v=[0]*(len(a)+len(b)-1)
    for i,fi in enumerate(a):
        for j,fj in enumerate(b): v[i+j]+=fi*fj
    return v
def compact(M):
    """Forget columns after their last edge; identify columns with identical neighborhoods.
    Occupancy count, not identity, suffices. Each choice has multiplicity #still free.
    """
    types=Counter(tuple(np.flatnonzero(col)) for col in M.T)
    # Resolve the rows touching the fewest distinct classes first.
    seq=sorted(range(len(M)), key=lambda i:sum(i in t for t in types))
    rows=[[]for _ in seq];retire=[0]*len(seq)
    colshift=0
    for t,cap in types.items():
        bits=cap.bit_length(); starts=[]
        for pos,row in enumerate(seq):
            if row in t:
                rows[pos].append((colshift,(1<<bits)-1,cap))
                starts.append(pos)
        retire[starts[-1]]|=((1<<bits)-1)<<colshift
        colshift+=bits
    shift=1<<colshift
    pool={0:1}
    for row,stop in zip(rows,retire):
        q=defaultdict(int)
        for key,w in pool.items():
            q[key&~stop]+=w
            for start,mask,count in row:
                free=count-((key>>start)&mask)
                if free:q[(key+shift+(1<<start))&~stop]+=free*w
        pool=q
    assert all(k%shift==0 for k in pool)
    return [pool.get(k*shift,0)for k in range(max(pool)//shift+1)]
def rook(M):
    """Count all k-edge matchings of one connected component, for each k."""
    if len(M)<M.shape[1]:M=M.T
    if M.shape[1]>=9:return compact(M)
    pool={0:1}
    for row in M:
        bits=sum(1<<int(x)for x in np.flatnonzero(row))
        z=pool.copy()
        for occ,count in pool.items():
            avail=bits & ~occ
            while avail:
                i=avail&(-avail)
                z[occ|i]=z.get(occ|i,0)+count
                avail-=i
        pool=z
    p=[0]*(M.shape[1]+1)
    for occ,c in pool.items():p[occ.bit_count()]+=c
    assert p[0]==1
    while p[-1]==0:p.pop()
    return p
def components(M):
    active=set(np.flatnonzero(M.any(axis=1)))
    while active:
        rows={active.pop()};cols=set()
        while True:
            cols.update(np.flatnonzero(M[list(rows)].any(0)))
            nxt=set(np.flatnonzero(M[:,list(cols)].any(1)))-rows
            if not nxt:break
            active.difference_update(nxt)
            rows.update(nxt)
        yield M[np.ix_(sorted(rows),sorted(cols))]
def dist(M):
    """Exact hit distribution in counts for one block.
    E z^X = sum_k r[k] (n-k)!/n! * (z-1)^k, r = rook numbers.
    """
    n=M.shape[0];r=[1]
    for l in components(M):r=polyprod(r,rook(l))
    p=[0]*len(r)
    for k,c in enumerate(r):
        x=c*math.factorial(n-k)
        for j in range(k+1):p[j]+=(-1)**(k-j)*x*math.comb(k,j)
    total=math.factorial(n)
    assert sum(p)==total and min(p)>=0
    assert sum(i*c*n for i,c in enumerate(p))==int(M.sum())*total
    div=math.gcd(*p)
    return [z//div for z in p]
def scores(db,seams):
    g=[1];hits=[];groups=set();typ=set();inform=0;by=[];ctr=Counter()
    for context,ss in blocks(seams):
        refs=db[context[0]]
        M=np.array([[a.left+b.right in refs for b in ss] for a in ss],dtype=bool)
        p=dist(M)
        f=bool(sum(x>0 for x in p)>1)
        inform+=f
        by.append(dict(context=context,n=len(ss),observed=int(M.trace()),expected=int(M.sum())/len(ss),informative=f))
        g=polyprod(g,p)
        for s in ss:
            if s.full in refs:
                groups.add(s.group);typ.add(s.full)
                hits.append(dict(context=context,seam=s.key,left=s.left,right=s.right,token=s.full,witness=refs[s.full]))
                ctr[len(s.full)//2,True]+=1
            else:ctr[len(s.full)//2,False]+=1
    obs=len(hits);total=sum(g)
    assert g[obs]>0
    expectation=Fraction(sum(i*c for i,c in enumerate(g)),total)
    pv=Fraction(sum(g[obs:]),total)
    binned={str(i*2):[ctr[i,True],ctr[i,True]+ctr[i,False]]for i in sorted(set(j for j,_ in ctr))}
    return dict(n=len(seams),observed=obs,types=len(typ),groups_with_hit=len(groups),expected=float(expectation),
                p_exact=str(pv),p=float(pv),pmf=[x/total for x in g],strata=len(by),informative=inform,
                minimum_tail=g[-1]/total,possible_hits=len(g)-1,by=by,hits=hits,lengthbins=binned)
def compare(z):
    base=z['distinct']['lengthbins']
    for how in ['marked','unmarked']:
        b=z[how]['lengthbins'];common=set(b)&set(base)
        n=sum(b[i][1]for i in common);true=sum(b[i][0]for i in common)
        e=sum(Fraction(b[i][1]*base[i][0],base[i][1])for i in common)
        z[how]['length_matched']=dict(eligible=n,miss=len(b)-len(common),uncovered_seams=z[how]['n']-n,
            observed=true,estimated_hits=float(e),fraction=true/n,distinct_join_rate=float(e/n))
def run(d):
    o={}
    for code in [u[:-4] for u in GERMAN]:
        db,S,_,meta=de(d,code)
        z={how:scores(db,[s for s in S['test']if s.how==how])for how in ['marked','unmarked','distinct']}
        compare(z)
        o[code]=dict(meta=meta,test=z)
    assert o['F120']['test']['marked']['p']<.05
    a=o['F120']['test']['marked']['length_matched'];assert a['fraction']>a['distinct_join_rate']
    for code in ['ZL3b-n.txt','IT2a-n.txt']:
        db,S,_,meta=vms(d,code)
        z={phase:{how:scores(db,[s for s in seams if s.how==how]) for how in ['m','am','none']}for phase,seams in S.items()}
        for phase,stats in z.items():
            for how,value in stats.items():value['bonferroni6']=min(1.,6*value['p'])
        o[code]=dict(meta=meta,**z)
    for phase in ['test','Q20']:
        for how in ['m','am','none']:
            it=o['IT2a-n.txt'][phase][how]['hits']
            for h in o['ZL3b-n.txt'][phase][how]['hits']:
                h['IT_same_seam_same_pieces_witness_line']=any(all(a[k]==h[k]for k in ['seam','left','right'])and
                   a['witness'].split(':')[0]==h['witness'].split(':')[0] for a in it)
    return o
def test():
    for n in range(1,8):
        r=np.random.default_rng(23827+n)
        for k in range(8):
            M=r.random((n,n))<k/7
            for c in components(M):assert compact(c)==rook(c)
            p=dist(M);b=Counter(int(M[np.arange(n),list(perm)].sum())for perm in itertools.permutations(range(n)))
            assert all(Fraction(y,sum(p))==Fraction(b[i],math.factorial(n))for i,y in enumerate(p))
if __name__=='__main__':
    test();D=Path(sys.argv[1]);out=run(D)
    for name,v in out.items():
        for phase,Z in v.items():
            if phase=='meta':continue
            for how,s in Z.items():
                print(name,phase,how,s['observed'],s['n'],'E=%.3f'%s['expected'],'p=%.5g'%s['p'],s['informative'],s['strata'],'max',s['possible_hits'],'minp=%.4g'%s['minimum_tail'])
    (Path(sys.argv[2])/'result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True)+'\n')

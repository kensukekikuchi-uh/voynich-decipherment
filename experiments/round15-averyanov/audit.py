"""Integer-only check independent of solver; no scipy imports needed for certificates."""
from grid import grids,target_lists,TRAIN,TEST,SIGNS,export
from collections import Counter,defaultdict
from pathlib import Path
import json,sys
def cuts(w,free):
    out=set()
    for offset in (0,1):
        if offset and (not free or w[:1]!='o'):continue
        for end in range(offset+1,len(w)):
            out.add((w[offset:end],w[end:]))
    return sorted(out)
def verify(rows,p,free,K=6):
    assert p['n']==len(rows)
    alphabet={};charges=p['charges']
    by={(s,j+1):(a,w)for s,j,a,w in rows}
    assert len(by)==len(rows)
    seen=set();Q=p['Q'];assert type(Q) is int and Q>0
    btotal=0;atom=0
    for s,j,b,L in charges:
        assert (s,j) not in seen and type(j)is int
        seen.add((s,j));a,w=by[s,j]
        assert type(b)is int and 1<=b<=Q
        btotal+=b
        options=cuts(w,free)
        assert len(options)==len(L)
        if not L:atom+=1
        for (h,t),x in zip(options,L):
            assert type(x)is int and 0<=x<=b
            alphabet.setdefault('L-'+a[0],Counter())[h]+=x
            alphabet.setdefault('R-'+a[1],Counter())[t]+=b-x
    alpha={h:max(u.values())for h,u in sorted(alphabet.items())if max(u.values())>0}
    u=sum(alpha.values());d=btotal-K*u
    lower=max(0,(d+Q-1)//Q)
    assert 0<=lower<=len(rows)
    return dict(n=len(rows),Q=Q,K=K,weighted=btotal,maxima_sum=u,difference=d,lower=lower,
      weighted_rows=len(charges),unchoppable_count=sum(not cuts(w,free)for s,j,a,w in rows),
      certified_no_cut_atoms=atom,by_cell=alpha)
def grouped():
    from recover import generate
    g=target_lists()[0];a=grids()[0]
    for idx,(k,m) in enumerate(g.items()):
        for kind,w in list(a.items())+[('planted',generate(m,260000+1000*idx,0)['true'])]:
            for part,S in [('train',TRAIN),('test',TEST),('full',SIGNS),('leaf',TEST[-2:])]:
                if kind=='planted' and part!='full':continue
                rows=[]
                for s in S:
                    assert len(m[s])==len(w[s])==30
                    for j,b in enumerate(m[s]):
                        if b is not None and w[s][j] is not None:rows.append((s,j,b,w[s][j]))
                yield '/'.join((k,kind,part)),rows
def inspect():
    allc=json.loads(Path('charges.json').read_text())
    end=json.loads(Path('terminals.json').read_text())
    out={}
    for name,rows in grouped():
        witness=defaultdict(set);rowset=set(rows)
        for s,j,a,w in rows:witness[a[1]].add(w[-1])
        need={k for k,v in witness.items()if len(v)>6}
        assert need==set(end.get(name,{}))
        for k in need:
            tt=end[name][k]
            assert len(tt)==len(witness[k])==len({w[-1]for _,_,_,w in tt})
            assert all(v[1]==k and (s,j-1,v,w)in rowset for s,j,v,w in tt)
        terminal_lb=sum(max(0,len(v)-6)for v in witness.values())
        rec=[]
        for suffix in ['literal','freeo']:
            nm=name+'/'+suffix;p=allc.pop(nm)
            counts=verify(rows,p,suffix=='freeo');counts['terminal_only']=terminal_lb
            out[nm]=counts
            rec.append(counts['lower'])
            if '/planted/'in nm:assert counts['lower']==0
        print(name,len(rows),*rec,'simple',terminal_lb)
    assert not allc
    export(out,'bounds.json')
if __name__=='__main__':inspect()

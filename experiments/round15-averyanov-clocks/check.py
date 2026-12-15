#!/usr/bin/env python3
"""Exact independent inverse clocks, standard library with sibling round15-averyanov."""
from pathlib import Path
import argparse,hashlib,gzip,os,sys,json
from collections import defaultdict,Counter
BASE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('ROUND15',BASE.parent/'round15-averyanov')).resolve()
SYS_HASH='8d7f91e048fef97d7fe6675c366f29a9b4459690cbed16df46f8882aa25a48af'
def check(p,z=None):
    if z:assert hashlib.sha256(p.read_bytes()).hexdigest()==z
    for t in p.read_text().splitlines():
        digest,name=t.split(maxsplit=1)
        assert hashlib.sha256((p.parent/name).read_bytes()).hexdigest()==digest,name
def clocks(gold):
    # Reconstruct the inverse independently: historical row r lands at slot
    # j = d(r+k) mod 30, since d is ±1. No gain-fitting or phase selection.
    for d in [1,-1]:
        for k in range(30):
            seq={}
            for s,labels in gold.items():
                row={d*(r+k)%30:q for r,q in enumerate(labels)}
                assert len(row)==len(labels)==30
                seq[s]=[row[j]for j in range(30)]
            yield d,k,seq
def simple(rows):
    T=defaultdict(set)
    for s,j,a,w in rows:T[a[1]].add(w[-1])
    return sum(max(0,len(u)-6)for u in T.values())
def run():
    from grid import SIGNS,TRAIN,TEST,grids,crib_astro,crib_vic,VIC,target_lists
    from recover import listed,encode,join,train,score
    from proof import lower,upper
    masks=grids()[0];A=crib_astro();V=crib_vic()[0]
    src={'Astrolabium':A,'Vic':{s:V[VIC[s]]for s in SIGNS}}
    author=target_lists()[0];positive=[];audit={};summary={}
    optima=json.loads((ROOT/'optima.json').read_text())
    for idx,(title,ordered) in enumerate(src.items()):
        allclock=list(clocks(ordered))
        assert len(allclock)==len({(d,k)for d,k,e in allclock})==60
        for d,k,seq in allclock:
            if d==1 and k==23:assert seq==author[title]
            assert all(sum(x is None for x in row)==int(s=='libra' and idx==0) for s,row in seq.items())
        for mode,(direction,phase) in enumerate([(1,7),(-1,11)]):
            # Forward implementation of challenge, distinct inverse used above.
            Y={s:[q[(direction*j-phase)%30]for j in range(30)]for s,q in ordered.items()}
            seed=611700+100*idx+mode
            parts=encode(Y,seed,mode);plain=join(parts)
            sizes={}
            for tag in ('first','single','both'):
                rows=[r for r in listed(plain,Y,SIGNS)if masks[tag][r[0]][r[1]]is not None]
                truth=[[s,j+1,*parts[s][j]]for s,j,b,w in rows]
                assert upper(rows,truth,'freeo')==0
                sizes[tag]=len(rows)
            accepts=transfers=0;known=None
            for d,k,comparison in allclock:
                tr=listed(plain,comparison,TRAIN)
                dom,info=train(tr)
                if dom is None:
                    assert (direction,phase)!=(d,k)
                    continue
                accepts+=1
                seen={a for _,_,a,_ in tr}
                whole=score(dom,listed(plain,comparison,TEST),seen)
                leaf=score(dom,listed(plain,comparison,TEST[-2:]),seen)
                ok=all(u['wrong']==0 and 5*u['correct']>=3*u['n'] for u in (whole,leaf))
                transfers+=int(ok)
                if (direction,phase)==(d,k):
                    assert comparison==Y
                    known=dict(held=[whole['correct'],whole['n']],leaf=[leaf['correct'],leaf['n']],passed=ok)
            assert known is not None
            positive.append(dict(source=title,seed=seed,prefer_o=mode,d=direction,k=phase,simulated_slots=sizes,
                train_consistent=accepts,transfer_pass=transfers,planted=known))
        for arm in ('first','single','both'):
            key=title+'_'+arm
            cert=json.loads(gzip.decompress((BASE/(key+'.json.gz')).read_bytes()))
            log=[]
            for d,k,seq in allclock:
                rows=[(s,j,seq[s][j],w)for s in SIGNS for j,w in enumerate(masks[arm][s])if w and seq[s][j]]
                expected={'first':270,'single':207,'both':145}[arm]
                assert expected-int(idx==0)<=len(rows)<=expected
                obj=cert.pop(f'{d},{k}')
                if isinstance(obj,dict)and 'feasible'in obj:
                    assert upper(rows,obj['feasible'],'freeo')==0
                    bound=0;status='feasible'
                elif isinstance(obj,dict)and 'unresolved'in obj:
                    bound=simple(rows);status='impossible'if bound else'unresolved'
                else:
                    bound=lower(rows,obj,True)[0]
                    assert bound>=1
                    status='impossible'
                lb=simple(rows)
                bound=max(lb,bound)
                if (d,k)==(1,23):
                    assert bound<=optima[title+'/'+arm+'/full']['freeo']['upper']
                log.append(dict(d=d,k=k,n=len(rows),terminal=lb,bound=bound,status=status))
            assert not cert
            audit[key]=log
            summary[key]=dict(tested=len(log),min_denominator=min(r['n']for r in log),max_denominator=max(r['n']for r in log),
                terminal_sufficient=sum(r['terminal']>0 for r in log),status=dict(Counter(r['status']for r in log)),
                lower_everywhere=min(r['bound']for r in log))
    return dict(positives=positive,summary=summary,certified=audit)
def main():
    p=argparse.ArgumentParser();p.add_argument('archive',type=Path)
    p.add_argument('--save',action='store_true')
    args=p.parse_args();os.environ['AVZIP']=str(args.archive.resolve())
    sys.path.insert(0,str(ROOT))
    check(ROOT/'SHA256SUMS',SYS_HASH)
    if not args.save:check(BASE/'SHA256SUMS')
    obj=run()
    if args.save:
        (BASE/'results.json').write_text(json.dumps(obj,indent=1)+'\n')
    else:assert obj==json.loads((BASE/'results.json').read_text())
    for label,row in obj['summary'].items():print(label,row)
    for row in obj['positives']:print(row)
if __name__=='__main__':
    if not __debug__:raise SystemExit("Run without -O")
    main()

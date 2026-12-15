"""Audit full reconstruction, block and form sensitivity, and simulation thresholds."""
from injection import *
from hashlib import sha256
from itertools import permutations
def reexec(rr,omit,which):
    sample=[t for t in rr if getattr(t,omit)!=which]
    groups0,_=groups(sample,'S','J')
    pairs=[]
    for tests,src in groups0:
        ctx=matches(src)
        pairs.append(([t.x for t in tests],[choose(ctx,t.left,t.right)[0]for t in tests]))
    x,w,u,v=stat(pairs)
    return dict(eligible=sum(len(k)for k,r in pairs),answers=w,correct=x,p=u/v)
def test(D):
    assert sha256((HERE6/'PLAN.md').read_bytes()).hexdigest()=='5e0392a20b53d1ef529046e1f834fee1e88b9aad0b017788a59e8174d5550d06'
    z=json.load(open(HERE6/'transfer.json'));tr=json.load(open(HERE6/'injection.json'))
    assert run(D)==z
    rng=np.random.default_rng(782294)
    for n in range(1,8):
        for _ in range(12):
            t=list(rng.integers(0,4,n));r=list(rng.integers(0,5,n))
            p=perm(t,r)
            brute=Counter(sum(int(x==y)for x,y in zip(t1,r))for t1 in permutations(t))
            assert max(brute)==len(p)-1
            assert all(Fraction(brute[i],factorial(n))==Fraction(x,sum(p)) for i,x in enumerate(p))
    out={}
    for i,c in enumerate(['F292','ZL3b-n.txt']):
        rr=get(D,c)
        for j,m in enumerate(['SJ','SB','JB']):
            seen=tr[c][m]
            a=scenarios(rr,m,85233+10*i+j,600,20 if i==0 else 60)
            assert a==seen
            assert a['raw_correct']==z[c][m]['summary']['correct']
        y=z[c]['SJ']['decisions']
        out[c]={}
        for k in ['x','group']:
            vals=set(t[k]for t in y)
            vals.update(w[k]for t in y for w in t['evidence'])
            out[c][k]={key:reexec(rr,k,key)for key in sorted(vals)}
    return out
if __name__=='__main__':
    out=test(Path(sys.argv[1]))
    for c in out:
        for k,v in out[c].items():
            print(c,k,len(v),'p range',min(q['p']for q in v.values()),max(q['p']for q in v.values()),
                  'nonpass',sum(q['p']>=1/(20 if c=='F292'else 60)for q in v.values()))
    (Path(sys.argv[2])/'omissions.json').write_text(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False)+'\n')

"""Prediction and exact conditional tail for S <- J, S <- B and J <- B."""
from positions import *
from functools import lru_cache
from fractions import Fraction
from math import factorial,comb,gcd
from score import polyprod,dist
import numpy as np
from dataclasses import asdict
@lru_cache(maxsize=20000)
def distribution(n,profile):
    # Each connected component of the positive edges is a complete rectangle:
    # all slots predicting a given x by all slots actually containing x.
    rook=[1]
    for a,b in profile:
        rook=polyprod(rook,[comb(a,t)*comb(b,t)*factorial(t)for t in range(1+min(a,b))])
    z=[0]*len(rook)
    for k,c in enumerate(rook):
        for j in range(k+1):z[j]+=c*factorial(n-k)*comb(k,j)*(-1)**(k-j)
    assert sum(z)==factorial(n) and min(z)>=0
    d=gcd(*z)
    return tuple(a//d for a in z)
def perm(truth,pred):
    a=Counter(truth);b=Counter(pred)
    assert len(truth)==len(pred)
    profile=tuple(sorted((a[x],b[x])for x in a if b[x]))
    return distribution(len(truth),profile)
def matches(src):
    ctx={}
    for x,rr in src.items():
        joint={};left={};right={}
        for a in rr:
            joint.setdefault((a.left,a.right),a)
            left.setdefault(a.left,a);right.setdefault(a.right,a)
        ctx[x]=joint,left,right
    return ctx
def choose(ctx,left,right):
    high=0;tops=[];evidence={}
    for x,(joint,l,r) in ctx.items():
        both=joint.get((left,right))
        using=[both]if both else[a for a in [l.get(left),r.get(right)]if a]
        score=3 if both else len(using)
        if score>high:tops=[];high=score
        if score==high and high:tops.append(x);evidence[x]=using
    win=tops[0]if len(tops)==1 else None
    return win,high,tops,evidence.get(win,[])
def stats(rows):
    data=defaultdict(list);n=0;pred=0;obs=0;z=[1];distinct=set();paper=set();inform=0;E=Fraction()
    for t in rows:data[t['side'],t['group']].append(t)
    for key,ss in data.items():
        truth=[u['x']for u in ss];pr=[u['predicted']for u in ss]
        counts=perm(truth,pr);z=polyprod(z,counts)
        n+=len(ss);pred+=sum(x is not None for x in pr)
        E+=Fraction(sum(truth.count(x)for x in pr),len(ss))
        inform+=sum(v>0 for v in counts)>1
        for x,y in zip(truth,pr):
            if x==y:obs+=1;distinct.add(x);paper.add(key[1])
    assert z[obs]>0 and Fraction(sum(c*i for i,c in enumerate(z)),sum(z))==E
    p=Fraction(sum(z[obs:]),sum(z))
    return dict(eligible=n,assigned=pred,correct=obs,types=len(distinct),groups=len(paper),
                informative=inform,expected=float(E),p_exact=str(p),p=float(p),minimum_tail=z[-1]/sum(z),
                possible_hits=len(z)-1,pmf=[v/sum(z)for v in z])
def measure(rr,method):
    bins,meta=groups(rr,*method)
    rows=[];limits=[]
    for tests,src in bins:
        ctx=matches(src)
        truth=[a.x for a in tests];M=np.zeros((len(tests),len(tests)),dtype=bool)
        pr=[]
        for k,a in enumerate(tests):
            winner,high,ties,ev=choose(ctx,a.left,a.right);pr.append(winner)
            assert all(b.side==a.side and b.group!=a.group and b.x==winner for b in ev)
            rows.append(dict(**asdict(a),predicted=winner,score=high,winners=ties,
                             correct=(winner==a.x),evidence=[asdict(t)for t in ev]))
            M[k]=[x==winner for x in truth]
        # Independent generic matching polynomial on real assignments.
        assert list(perm(truth,pr))==dist(M)
        limits.append(perm(truth,truth)[-1]/sum(perm(truth,truth)))
    s=stats(rows)
    import math
    s['p_if_every_slot_correct']=math.prod(limits)
    s['bonferroni3']=min(1,3*s['p'])
    for index in ['group','x']:
        # Leave the group out of scoring as a query. Do not refit or alter the offered bag.
        s['omit_scored_'+index]={}
        for key in sorted(set(t[index]for t in rows if t['correct'])):
            selected=[t for t in rows if t[index]!=key]
            temp=stats(selected)
            s['omit_scored_'+index][key]={j:temp[j]for j in ['eligible','assigned','correct','expected','p']}
    return dict(meta=meta,summary=s,decisions=rows)
def cross(out):
    for m in ['SJ','SB','JB']:
        zl=out['ZL3b-n.txt'][m];it=out['IT2a-n.txt'][m]
        n=0;n_any=0
        for t in zl['decisions']:
            alts=[v for v in it['decisions']if all(v[h]==t[h] for h in ['kind','locus','left','x','right'])]
            t['IT2a_same_window_correct']=len(alts)==1 and alts[0]['correct']
            n+=int(t['correct']and t['IT2a_same_window_correct'])
            n_any+=int(len(alts)==1)
        zl['summary']['IT_same_window']=n_any
        zl['summary']['IT_both_correct_same_window']=n
def run(D):
    out={}
    for f in CODES:
        rr=get(D,f)
        out[f]={m:measure(rr,m)for m in ['SJ','SB','JB']}
    cross(out)
    return out
if __name__=='__main__':
    z=run(Path(sys.argv[1]))
    for f,vals in z.items():
        for m,q in vals.items():
            s=q['summary'];print(f,m,s['eligible'],s['assigned'],s['correct'],s['types'],s['groups'],'E %.3f'%s['expected'],
              'p %.4g'%s['p'],'p_min %.4g'%s['minimum_tail'],s.get('IT_both_correct_same_window',''))
    (Path(sys.argv[2])/'transfer.json').write_text(json.dumps(z,indent=2,sort_keys=True,ensure_ascii=False)+'\n')

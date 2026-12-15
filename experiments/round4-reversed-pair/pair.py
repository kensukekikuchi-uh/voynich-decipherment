"""Single pre-fixed test for X.V (V o-initial) in one line and qV.X in another.
Use Python 3.11+, standard library. No markup is executed. See PLAN.md.
"""
from collections import Counter,defaultdict
from pathlib import Path
from fractions import Fraction as F
from math import factorial,comb,gcd,log10,prod
from functools import reduce
from dataclasses import dataclass,asdict
import sys,re
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round2-abbreviation'))
from prepare import check,getgroups,write
from fetch import IVTFF
G=getgroups()
VT='e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'
def tokens(s):
    s=s.strip().replace('<%>','').replace('<$>','')
    s=re.sub(r'^(?:<![NEWS]>)+','',s)
    s=re.sub(r'<[^>]*>|\[[^\]]*\]','?',s).replace('{','').replace('}','')
    return tuple(w if re.fullmatch('[a-z]+',w)else '' for w in s.split('.'))
def rows(data):
    for row in data:
        m=re.fullmatch(r'<([^.>]+)\.(\d+),(.)(P.)>\s*(.*)',row)
        if not m:continue
        p,n,_,t,s=m.groups()
        yield p,int(n),t,tokens(s)
def isx(w):return len(w)>=4 and not w.startswith(('o','qo'))
def isv(w):return len(w)>=5 and w.startswith('o')
def discovery(data):
    a={p+'.'+str(n):(t,w)for p,n,t,w in rows(data)if p=='f67r2'}
    lab=next(tokens(r.split('>',1)[1])for r in data if r.startswith('<f68r1.21,@Ls>'))
    assert lab==('ockhy',)
    t,w=a['f67r2.42'];u,z=a['f67r2.74']
    assert t=='Pb'and u=='P0'and w[1:3]==('chos','ockhy')and z[3:6]==('oeeos','qockhy','chos')
    return {'f68r1.21.Ls':lab[0],'f67r2.42.Pb':w[1:3],'f67r2.74.P0':z[4:6]}
@dataclass(frozen=True)
class Slot:
    p:str
    n:int
    t:str
    field:int
    preceding:str # preceding final only
    v:str
    x:str # empty for ineligible X
    def key(self):return self.p,self.preceding,len(self.v),self.v[-1]
    def valid(self,v,dx):
        if not self.x:return []
        return sorted(dx.get((self.p,v,self.x),set())-{self.n})
def select(data,discover=False):
    dx=defaultdict(set);slots=defaultdict(list);lines=Counter();seen=set();npair=0
    for p,n,t,w in rows(data):
        if G[p]['bifolium'].startswith('I/')!=discover:continue
        assert (p,n)not in seen;seen.add((p,n));lines[t]+=1
        for x,v in zip(w,w[1:]):
            if isx(x)and isv(v):dx[p,v,x].add(n);npair+=1
        for j,(b,q,x) in enumerate(zip(w,w[1:],w[2:]),2):
            if not(b and x and q.startswith('q') and isv(q[1:])):continue
            r=Slot(p,n,t,j,b[-1],q[1:],x if isx(x)else '')
            slots[r.key()].append(r)
    return lines,dx,npair,slots
def reduce_counts(h):
    g=reduce(gcd,h.values())
    return {k:v//g for k,v in sorted(h.items())if v}
def convolve(a,b):
    c=Counter()
    for i,x in a.items():
        for j,y in b.items():c[i+j]+=x*y
    return reduce_counts(c)
def hist(A):
    """Exact histogram via rook numbers of allowed success squares and inclusion/exclusion."""
    n=len(A);edges=sum(map(sum,A));diag=sum(row[i]for i,row in enumerate(A))
    if not edges:return {0:1}
    if edges==n*n:return {n:1}
    if sum(map(any,A))>sum(map(any,zip(*A))):A=list(zip(*A))
    d=Counter({0:1})
    for col in zip(*A):
        avail=[1<<i for i,v in enumerate(col)if v]
        if not avail:continue
        e=d.copy()
        for prev,ways in d.items():
            for bit in avail:
                if not(prev&bit):e[prev|bit]+=ways
        d=e
    rook=Counter()
    for m,v in d.items():rook[m.bit_count()]+=v
    N={i:sum((-1)**(k-i)*comb(k,i)*v*factorial(n-k)for k,v in rook.items()if k>=i)
       for i in range(max(rook)+1)}
    assert min(N.values())>=0 and sum(N.values())==factorial(n)and N[diag]>0
    assert sum(i*v for i,v in N.items())*n==edges*factorial(n)
    return reduce_counts(N)
def probability(x):
    return dict(exact=str(x),decimal=float(x))
def analyze(data):
    lines,dx,npair,slots=select(data)
    actual=[];live=[];sizes=Counter();fluctuating=0;movable=0;posslots=0;adj=0;possible=0;more=0
    total=0;ns=0;nx=0;den_log10=0.;uniq_log10=0.;null={0:1};bf=defaultdict(lambda:[0,F(0)])
    for key,L in sorted(slots.items()):
        p=key[0];bif=G[p]['bifolium'];n=len(L);sizes[n]+=1
        den_log10+=log10(factorial(n));mult=Counter(r.v for r in L)
        uniq_log10+=log10(factorial(n)//prod(factorial(v)for v in mult.values()))
        if len(mult)>1:movable+=n;more+=1
        ns+=n;nx+=sum(bool(r.x)for r in L)
        A=[[int(bool(r.valid(s.v,dx)))for s in L]for r in L]
        y=sum(row[i]for i,row in enumerate(A));ex=F(sum(map(sum,A)),n)
        total+=y;bf[bif][0]+=y;bf[bif][1]+=ex
        if not ex:continue
        h=hist(A);null=convolve(null,h)
        if len(h)>1:fluctuating+=n
        adj+=sum(any(row)and not all(row)for row in A)
        possible+=sum(map(any,A));posslots+=n
        live.append(dict(block=key,n=n,allowed_columns_zero_based=[[i for i,v in enumerate(row)if v]for row in A],
                         observed=y,expected=probability(ex),reduced_hist=h,
                         rows=[dict(n=r.n,field=r.field,v=r.v,x=r.x)for r in L]))
        for i,r in enumerate(L):
            if A[i][i]:
                actual.append(dict(**asdict(r),v_donor_lines=r.valid(r.v,dx),bifolium=bif,
                                   slot_probability=probability(F(sum(A[i]),n))))
    weight=sum(null.values())
    expected=F(sum(k*v for k,v in null.items()),weight)
    assert total==len(actual)and expected==sum(t[1]for t in bf.values())
    above=[b for b,(o,e)in sorted(bf.items()) if o>e]
    p=F(sum(v for k,v in null.items()if k>=total),weight)
    return dict(P_lines=sum(lines.values()),line_types=lines,XV_occurrences=npair,XV_distinct_panel_pairs=len(dx),
                qV_slots=ns,qV_with_eligible_X=nx,total_strata=len(slots),strata_size_frequency=sizes,
                panels_with_slots=len({key[0]for key in slots}),bifolia_with_slots=len(bf),
                strata_with_distinct_forms=more,slots_in_distinct_form_strata=movable,
                log10_permutations=round(den_log10,6),log10_distinct_assignments=round(uniq_log10,6),
                strata_with_possible_success=len(live),slots_in_strata_with_possible_success=posslots,
                slots_with_possible_success=possible,slots_with_variable_individual_success=adj,
                strata_with_variable_total=sum(len(b['reduced_hist'])>1 for b in live),
                slots_in_variable_strata=fluctuating,
                observed=total,expected=probability(expected),p_ge=probability(p),reduced_hist=null,
                lowest_reachable=min(null),highest_reachable=max(null),best_p_ge=probability(F(null[max(null)],weight)),
                observed_above_expected=total>expected,bifolia_above_expected=above,
                bifolia_with_positive_expectation={b:dict(observed=o,expected=probability(e))for b,(o,e)in sorted(bf.items())if e},
                hit_V=Counter(h['v']for h in actual),hit_X=Counter(h['x']for h in actual),hits=actual,
                strata_nonzero=live)
def compare(results):
    out={}
    for f,x in results.items():
        out[f]={(r['p'],r['n'],r['v'],r['x']):set(r['v_donor_lines'])for r in x['hits']}
    common=set.intersection(*(set(d)for d in out.values()))
    return [dict(p=k[0],q_row=k[1],v=k[2],x=k[3],v_rows=sorted(t))for k in sorted(common)if(t:=set.intersection(*(d[k]for d in out.values())))]
def main(D):
    specs={D/f:h for f,h in IVTFF.items()}
    specs[D/'VT0e-n.txt' if (D/'VT0e-n.txt').exists() else HERE.parent/'structure/VT0e-n.txt']=VT
    observations={};results={}
    for path,h in specs.items():
        data=check(path,h).read_text('latin1').splitlines()
        observations[path.name]=discovery(data)
        _,dx,_,sl=select(data,True)
        assert any(42 in r.valid(r.v,dx)for L in sl.values()for r in L if r.n==74 and r.p=='f67r2'and r.v=='ockhy')
        if path.name not in IVTFF:continue
        res=results[path.name]=analyze(data)
        print(path.name,{k:res[k]for k in ('P_lines','XV_occurrences','qV_slots','qV_with_eligible_X','strata_with_variable_total',
                        'observed','expected','p_ge','best_p_ge','bifolia_above_expected','reduced_hist')})
    z=results['ZL3b-n.txt']
    passed=F(z['p_ge']['exact'])<=F(1,20) and len(z['bifolia_above_expected'])>=3 and all(r['observed_above_expected']for r in results.values())
    write(HERE/'results.json',dict(frozen_plan_sha256='b79b88a392c5ffe5ba4ff8c98a6edf6d493c7cd9c85683d973623d87e42e05a9',
            discovery=observations,other_quires=results,common_anchors=compare(results),success_criteria_met=passed))
if __name__=='__main__':
    check(HERE/'PLAN.md','b79b88a392c5ffe5ba4ff8c98a6edf6d493c7cd9c85683d973623d87e42e05a9')
    main(Path(sys.argv[1]))

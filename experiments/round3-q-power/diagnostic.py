"""Independent exact conditional coefficient, recovery power, and paired calibration.
Counts use integer polynomials. β fitting and gain use natural-log floating point.
"""
from pathlib import Path
from collections import defaultdict,Counter
from fractions import Fraction
import hashlib,os,json,sys,math
HERE=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',HERE.parent))
A=ROOT/'round3-q-marker'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(x,name): (HERE/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
assert __debug__
for f,h in [('codec.py','42d52902d287843e8391d1768f51b154cfc0ab1703aa31bdf47031e5911c794c'),
           ('slots.json','aad020a26486deaa1c7dfef5129fad9825276a4afc2dbb1a4833a92dff5fd6c8')]:
    assert digest(A/f)==h
assert digest(HERE/'PLAN.txt')=='12f10f22e330d5db74d404b761de7f2ad2c029b0672773b72a9cac36a2747424'
sys.path.insert(0,str(A))
from codec import read,entries
def rn(x):return round(float(x),10)
def conv(a,b):
    z=[0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):z[i+j]+=x*y
    return z
def flag(r):return int(r.base[2:3]=='a')
def groups(rows):
    g=defaultdict(list)
    for a in rows:g[a.page,a.hand,a.j,a.a,a.x].append(a)
    return list(g.values())
class CountLaw:
    def __init__(self,rows):
        self.n=len(rows);self.ones=sum(i.bit for i in rows)
        self.total_hits=sum(i.bit*flag(i) for i in rows)
        self.poly=[1];self.offset=0;self.ncells=0;self.movable=0
        self.summary=Counter();self.cnt=0
        denominator=1;four=1
        for vals in groups(rows):
            self.cnt+=1;n=len(vals);r=sum(map(flag,vals));m=sum(i.bit for i in vals)
            lo=max(0,m-(n-r));hi=min(m,r)
            coeff=[math.comb(r,i)*math.comb(n-r,m-i)for i in range(lo,hi+1)]
            assert sum(coeff)==math.comb(n,m)
            self.offset+=lo
            if lo==hi:continue
            self.summary[n,r,m]+=1;self.ncells+=1;self.movable+=n
            self.poly=conv(self.poly,coeff);denominator*=sum(coeff)
            four*=sum(v*4**k for k,v in enumerate(coeff))
        self.h=self.total_hits-self.offset
        assert 0<=self.h<len(self.poly)
        self.d=sum(self.poly);self.d4=sum(x*4**j for j,x in enumerate(self.poly))
        assert self.d==denominator and self.d4==four
        self.lprob=[math.log(x)-math.log(self.d)for x in self.poly]
        self.expected=sum(i*x for i,x in enumerate(self.poly))/self.d
    def logZ(self,b):
        w=[l+i*b for i,l in enumerate(self.lprob)];m=max(w)
        q=[math.exp(a-m)for a in w];d=math.fsum(q)
        return m+math.log(d),math.fsum(i*p for i,p in enumerate(q))/d
    def coef(self,h):
        # Penalty b²/2 means h-E_b[h]-b vanishes at the optimum.
        if h*self.d==sum(i*x for i,x in enumerate(self.poly)):return 0.
        lo=-len(self.poly);hi=len(self.poly)
        for _ in range(60):
            b=.5*(lo+hi);_,mu=self.logZ(b)
            if mu+b<h:lo=b
            else:hi=b
        b=.5*(lo+hi)
        assert abs(self.logZ(b)[1]+b-h)<1e-8
        return b
    def tail_num(self,b,h):
        if b==0:return self.d
        return sum(self.poly[h:]if b>0 else self.poly[:h+1])
    def passing(self,b):
        if b==0:return []
        z=self.logZ(b)[0]
        return [i for i in range(len(self.poly))if i*b-z>1e-10 and 200*self.tail_num(b,i)<=self.d]
    def weights(self,d):
        if d==1:return self.poly,self.d
        assert d==4
        return [v*4**k for k,v in enumerate(self.poly)],self.d4
    def prob_pass(self,b,d):
        w,n=self.weights(d)
        return Fraction(sum(w[i]for i in self.passing(b)),n)
    def score(self,b,h=None):
        if h is None:h=self.h
        z,_=self.logZ(b)
        gain=(h*b-z)/math.log(2)
        p=self.tail_num(b,h)/self.d
        return dict(hit=h+self.offset,gain_bits=rn(gain),p=rn(p),pass_rule=h in self.passing(b))
    def report(self,b):
        return dict(n=self.n,n_marks=self.ones,n_cells=self.cnt,movable_cells=self.ncells,
                    movable_slots=self.movable,support=[self.offset,self.offset+len(self.poly)-1],
                    expected_null=rn(self.expected+self.offset),
                    histogram={','.join(map(str,k)):v for k,v in sorted(self.summary.items())},**self.score(b))
def alternate(rows,b):
    # Different recurrence over positions, not over counts with z=a.
    total=0.
    for vals in groups(rows):
        m=sum(i.bit for i in vals);a=[0.]*(m+1);a[0]=1.
        for v in vals:
            w=math.exp(b*flag(v))
            for j in range(m,0,-1):a[j]+=w*a[j-1]
        total+=b*sum(i.bit*flag(i)for i in vals)-math.log(a[-1]/math.comb(len(vals),m))
    return total/math.log(2)
def integrate(laws,d):
    O,M,T=laws['O'],laws['M'],laws['T'];wo,den=O.weights(d)
    M1,T1,J,P=map(Fraction,[0,0,0,0])
    for j,w in enumerate(wo):
        b=O.coef(j);pw=Fraction(w,den)
        a=M.prob_pass(b,d);u=T.prob_pass(b,d)
        M1+=pw*a;T1+=pw*u;J+=pw*a*u
        if b>0:P+=pw
    assert 0<=J<=min(M1,T1)<=1
    if d==1:assert J<=Fraction(1,200**2)
    return dict(M=rn(M1),T=rn(T1),both=rn(J),P_coefficient_positive=rn(P))
def analysis(which):
    rows,mask=entries(read(which));assert mask==json.loads((A/'slots.json').read_text())[which]
    sets={k:[r for r in rows if r.block==k]for k in 'OMT'}
    laws={k:CountLaw(s)for k,s in sets.items()}
    b=laws['O'].coef(laws['O'].h)
    out=dict(coefficient=rn(b),odds=rn(math.exp(b)),by_block={})
    for k,law in laws.items():
        p=law.report(b)
        w,den=law.weights(4)
        p['post_check_expected_if_OR4']=rn(law.offset+sum(i*x for i,x in enumerate(w))/den)
        assert abs(p['gain_bits']-alternate(sets[k],b))<1e-7
        if k=='O':
            p.pop('p');p.pop('pass_rule')
        else:
            p['by_sheet_bits']={s:rn(alternate([r for r in sets[k]if r.sheet==s],b))
                            for s in sorted(set(r.sheet for r in sets[k]))}
            assert abs(p['gain_bits']-sum(p['by_sheet_bits'].values()))<1e-7
        print(which,'odds',out['odds'],k, {a:b for a,b in p.items()if a!='histogram'},flush=True)
        out['by_block'][k]=p
    out['power']={f'OR{d}':integrate(laws,d)for d in(1,4)}
    print(which,out['power'],flush=True)
    return out
if __name__=='__main__':
    put({tag:analysis(tag)for tag in ('ZL','IT','RF')},'diagnostic.json')

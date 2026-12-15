"""Independent standard-library check. Uses codec.py for extraction, not trial.py.
An exact oracle-power calculation is just for the artificial z=a effect, NOT a new test of the manuscript.
"""
from codec import *
import gzip
Dir=D
def rn(a):return round(float(a),8)
def fit(rows):
    c=defaultdict(Counter)
    for r in rows:
        for k in ((),(r.a,),(r.a,r.x),(r.a,r.x,r.base[2:3]or '#')):c[k][r.bit]+=1
    def pred(r):
        p=.5;vec=[]
        for k in ((),(r.a,),(r.a,r.x),(r.a,r.x,r.base[2:3]or '#')):
            t=1 if not k else 8
            v=c.get(k,Counter());p=(t*p+v[1])/(t+v.total())
            vec.append(p)
        return vec
    return pred,{','.join(k):[d[1],d.total()]for k,d in c.items()}
def coefficient(values,m):
    polynomial=[1.]
    for v in values:
        a=[0.]*(len(polynomial)+1)
        for j,b in enumerate(polynomial):
            a[j]+=b;a[j+1]+=b*v
        polynomial=a
    return polynomial[m]
def compare(obs,pred,mode,src):
    cells=defaultdict(list);level=3 if mode=='second'else 2
    ratios=[]
    for r in obs:
        key=(r.page,r.hand,r.j,r.a)
        if level==3:key+=(r.x,)
        if mode=='length':key+=(len(r.base),)
        probs=pred(r);v=probs[level];w=probs[level-1]
        cells[key].append((r.bit,v/(1-v)))
        ratios.append(math.log2(v/w if r.bit else (1-v)/(1-w)))
    expected=uniform=observed=0.
    for key,values in cells.items():
        n=len(values);m=sum(i for i,v in values)
        if not m or m==n:continue
        u=math.log2(math.comb(n,m))
        value=coefficient([v for i,v in values],m)
        uniform+=u
        observed+=u+math.fsum(math.log2(v)for i,v in values if i)-math.log2(value)
        expected+=u+math.fsum(math.log2(v)for i,v in values)*(m/n)-math.log2(value)
    out=dict(gain=rn(observed),conditional_bits_uniform=rn(uniform),under_null_exact=rn(expected),
             raw_gain_bpt=rn(sum(ratios)/len(obs)))
    assert all(abs(v-src[k])<1e-6 for k,v in out.items())
    return out
def oracle(obs):
    # If given the privileged bit z=a and odds ratio 4, count sufficient placements exactly.
    # Condition only on cell sizes, z and marker count; do NOT measure the observed arrangement.
    cells=defaultdict(Counter)
    for r in obs:
        g=cells[r.page,r.hand,r.j,r.a,r.x];g['n']+=1;g['h']+=r.base[2:3]=='a';g['m']+=r.bit
    base=[1];alternative=[1];ng=0;nd=0
    def multiply(a,b):
        t=[0]*(len(a)+len(b)-1)
        for i,v in enumerate(a):
            for j,w in enumerate(b):t[i+j]+=v*w
        return t
    for c in cells.values():
        m,h,n=c['m'],c['h'],c['n'];lo=max(0,m+h-n);hi=min(m,h)
        if hi==lo:continue
        ng+=1;nd+=n
        k=range(lo,hi+1)
        co=[math.comb(h,t)*math.comb(n-h,m-t)for t in k]
        assert sum(co)==math.comb(n,m)
        base=multiply(base,co);alternative=multiply(alternative,[v*4**j for j,v in enumerate(co)])
    threshold=next(k for k in range(len(base)+1) if sum(base[k:])*200<=sum(base))
    return dict(informative_groups=ng,informative_slots=nd,minimum_offset_above_feasible_low=threshold,
                exact_null_tail=rn(sum(base[threshold:])/sum(base)),exact_power=rn(sum(alternative[threshold:])/sum(alternative)))
def main():
    assert check()==4372
    observed=json.loads((D/'observed.json').read_text());out={}
    for k in SRC:
        rows,mask=entries(read(k));assert mask==json.loads((D/'slots.json').read_text())[k]
        fn,data=fit([r for r in rows if r.block=='O'])
        assert data==json.loads((D/'training.json').read_text())[k]
        result=out[k]={}
        for kind,sections in observed[k].items():
            q=result[kind]={}
            for b in 'MT':
                z=[r for r in rows if r.block==b]
                q[b]=compare(z,fn,kind,sections[b])
        if k=='ZL':
            out['oracle_calibration_only']={b:oracle([r for r in rows if r.block==b])for b in 'OMT'}
            examples={}
            for b in 'OMT':
                z=[r for r in rows if r.block==b and r.a=='y']
                examples[b]={x:[sum(r.bit for r in z if r.x==x),sum(1 for r in z if r.x==x)] for x in sorted({r.x for r in z})}
            out['after_y']=examples
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':
    if not __debug__:raise SystemExit('assertions required')
    main()

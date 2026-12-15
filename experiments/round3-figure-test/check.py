#!/usr/bin/env python3
"""Offline analysis. No numerical libraries required."""
import math,re,sys,random,string,json,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from statistics import mean
HERE=Path(__file__).resolve().parent
def read(f):return json.loads((HERE/f).read_text())
def sha(f):return hashlib.sha256((HERE/f).read_bytes()).hexdigest()
def leaf(s):return int(re.match(r'^f(\d+)',s)[1])
def first(c):
    z=Counter()
    for t,w in c.items():z[t[0]]+=w
    return z
def smooth(z):
    n=sum(z.values())+13.
    return {j:(z.get(j,0)+.5)/n for j in string.ascii_lowercase}
def dist(d):
    # The old break training reference, used for the retrospective part, does
    # not enter these p_B, p_R, p_N. Only the pharmaceutical labels are reused.
    tr=d['train'];p={}
    for k in ('B','R'):
        p[k]=smooth(Counter(v[k][0] for v in tr.values()))
    c=Counter()
    for v in tr.values():
        for t in v['N']:c[t[0]]+=1./len(v['N'])
    p['N']=smooth(c)
    p['L']=smooth(first(d['training_old']['L']))
    assert all(abs(sum(v.values())-1)<1e-10 for v in p.values())
    return p
def pct(v):
    v=sorted(v)
    if not v:return None
    def at(p):
        x=p*(len(v)-1);j=int(x);r=x-j
        return round(v[j]*(1-r)+v[min(j+1,len(v)-1)]*r,6)
    return [at(.025),at(.975)]
def stats(samples):
    if not samples:return {'n':0}
    z=defaultdict(list)
    for loc,t in samples.items():z[leaf(loc)].append(t)
    s=[(sum(v),len(v)) for k,v in sorted(z.items())];n=len(s)
    rand=random.Random(924720);q=[]
    for i in range(5000):
        a=b=0
        for j in range(n):
            x,y=s[rand.randrange(n)];a+=x;b+=y
        q.append(a/b)
    return {'n':len(samples),'leaves':len(s),'mean':round(mean(samples.values()),6),'interval':pct(q)}
def retrospective(d):
    tr={k:v for k,v in d['train'].items() if v['N']};a=d['training_old']
    p={k:smooth(first(c)) for k,c in a.items()}
    def contrast(t,secondary):
        s=math.log2(p['B'][t[0]]/p['I'][t[0]])
        if not secondary:return s
        def q(k):return (a[k].get(t,0)+.25)/(sum(a[k].values())+175.5)
        return .5*(s+math.log2(q('B')/q('I')))
    out={}
    for sec in (False,True):
        t={}
        for k in 'BRI':
            t[k+'_N']=stats({loc:contrast(v[k],sec)-mean(contrast(x,sec) for x in v['N']) for loc,v in tr.items()})
        t['R_I']=stats({loc:contrast(v['R'],sec)-contrast(v['I'],sec) for loc,v in tr.items()})
        out['both' if sec else 'first']=t
    return out
def hidden(rows,p,k,l,which):
    """Within each held row rank a designated onset k against l; M is a different
    line's neutral word with the same number of words left. N is averaged within row."""
    def val(t):return math.log2(p[k][t]/p[which][t])
    scores={};wins={}
    for loc,r in sorted(rows.items()):
        if not r[l]:continue
        x=val(r[k]);ys=r[l] if l=='N' else [r[l]['initial'] if l=='M' else r[l]]
        d=[x-val(t) for t in ys]
        scores[loc]=mean(d)
        wins[loc]=mean(1. if g>0 else (.5 if g==0 else 0.) for g in d)
    return {'delta':stats(scores),'rank':stats(wins)}
def oracle(p,c):
    """Concave log likelihood on simplex. Cyclic exact pairwise maximization.
    Tangent bound: opt - logL(w) <= max_i grad_i(logL(w)) - w·grad(logL(w)).
    This bound is in bits per event; no assumption of a correct prior."""
    n=sum(c.values());t=[(m/n,tuple(p[k][g] for k in 'BNL')) for g,m in sorted(c.items())]
    w=[1./3]*3
    for rep in range(2500):
        for i,j in ((0,1),(0,2),(1,2)):
            u=w[i]+w[j]
            if u<1e-14:continue
            z=3-i-j
            a=[(f*(d[i]-d[j]),w[z]*d[z]+u*d[j],d[i]-d[j]) for f,d in t]
            def deriv(x):return sum(q/(c2+x*g) for q,c2,g in a)
            if deriv(0)<=0:x=0
            elif deriv(u)>=0:x=u
            else:
                lo,hi=0.,u
                for _ in range(50):
                    mid=(lo+hi)/2
                    if deriv(mid)>0:lo=mid
                    else:hi=mid
                x=(lo+hi)/2
            w[i]=x;w[j]=u-x
        rate=lambda a:sum(f*g for f,g in zip(a,w))
        r=[(f,r,rate(r)) for f,r in t]
        gap=(max(sum(f*a[i]/m for f,a,m in r) for i in range(3))-1)/math.log(2.)
        if gap<1e-10:break
    assert gap<1e-8
    ll=sum(f*math.log2(m) for f,a,m in r)
    plain={k:sum(m*math.log2(p[k][g]) for g,m in sorted(c.items()))/n for k in 'RBNL'}
    assert ll+1e-8>=max(plain[k] for k in 'BNL')
    return {'weights':{k:round(u,7) for k,u in zip('BNL',w)},
            'max_gap_bits':max(0.,round(gap,12)),'forecast_minus_oracle':round(plain['R']-ll,7),
            'forecast_minus_source':{k:round(plain['R']-plain[k],7) for k in 'BNL'}}
def experiment(d):
    p=dist(d);res={'retro':retrospective(d),'panels':{}}
    for key,rows in sorted(d['test'].items()):
        c=Counter(v['R'] for v in rows.values())
        r={'n':len(rows),'hands':Counter(v['hand'] for v in rows.values()),'leaves':len(set(leaf(k) for k in rows)),
           'pages':len(set(k.split('.')[0] for k in rows)),'R_counts':dict(c)}
        if rows:
            r['oracle']=oracle(p,c)
            for i,j,z in [('R','N','N'),('R','M','N'),('R','B','B'),('B','N','N')]:
                r[i+'_'+j]=hidden(rows,p,i,j,z)
            r['distinct_M']=len(set((v['M']['locus'],v['M']['index']) for v in rows.values() if v['M']))
        res['panels'][key]=r
    return res
def precheck(d):
    assert sha('PLAN.md')=='7d1829e418e796514e98ad4c3077b348bbbf94e9db9fd1c4eb5d8c1aa521bcb5'
    assert sha('decisions.json')=='3ac3ec46cad180828bd732686493d32806dc6dbbe687374f6c0a6127af8c2352'
    A=read('decisions.json');C=read('candidates.json');H=read('inspected.json')
    assert set(A)==set(H)==set(C) and len(C)==36
    assert len(d['train'])==126 and sum(d['training_old']['L'].values())==79
    assert set(map(leaf,C)).isdisjoint(set(map(leaf,d['train']))|{88,89})
    for k,r in d['test'].items():
        a=d['audit'][k];assert len(r)==a['used']
        assert a['interrupted']==sum(a.get(key,0) for key in ['used','no_prior','no_first','no_visual_consensus','no_nonfinal','no_inside'])
        for loc,w in r.items():
            p=loc.split('.')[0];n=w['total'];j=w['j'];assert 1<j<n
            g=next(b for b in C[p]['candidates'] if b['name']==loc+'w'+str(j))
            assert g['agreement'] and g['stop']-g['start']>=40 and g['name'].split('.')[1] not in A[p][1]
            assert all(t not in (j,j-1) and 1<t<n for t in w['N_indices'])
            assert len(w['N'])==len(w['N_indices'])
            m=w['M']
            if m:assert m['locus']!=loc and m['locus'].split('.')[0]==p and m['total']-m['index']==n-j
def check_geo(d):
    assert sha('GEOMETRY.md')=='fada96e8f2d373e9cb812452426c4df23975e416722f4e5a305e57f57f386cc3'
    geo=read('geometry.json');C=read('candidates.json');p=dist(d);ret={}
    for key,set_ in geo.items():
        res={};rank={};used=set();dx=[];ds=[]
        for loc,q in set_['pairs'].items():
            a=q['R'];b=q['X'];f=loc.split('.')[0];w=q['width']
            assert f==b['row'].split('.')[0] and b['row']!=loc and w==C[f]['width']
            assert a['j']==d['test'][key][loc]['j'] and a['initial']==d['test'][key][loc]['R']
            ref=(b['row'],b['j']);assert ref not in used;used.add(ref)
            dx.append(abs(a['x']-b['x']));ds.append(abs(a['span']-b['span']))
            assert max(dx[-1],ds[-1])<=.055*w
            def value(z):return math.log2(p['R'][z['initial']]/p['N'][z['initial']])
            v=value(a)-value(b);res[loc]=v;rank[loc]=1 if v>0 else (.5 if v==0 else 0)
        valid=len(res)>=15 and len(set(map(leaf,res)))>=8
        ret[key]={'measurable':set_['eligible'],'passes_min_n':valid,'delta':stats(res),
                  'rank':stats(rank),'max_dx':max(dx) if dx else None,'max_ds':max(ds) if ds else None}
    return ret
if __name__=='__main__':
    d=read('numbers.json');precheck(d);r=experiment(d);r["geometry"]=check_geo(d);print(r["geometry"])
    if '--write' in sys.argv:(HERE/'results.json').write_text(json.dumps(r,sort_keys=True,indent=1)+'\n')
    assert r==read('results.json')
    print('Retro:',r['retro'])
    for k,v in r['panels'].items():
        print(k,v.get('n'),v.get('leaves'),v.get('hands'),v.get('oracle'))
        for c in ['R_N','R_M','R_B','B_N']:print(c,v.get(c))
    print('OK: imagery references, matched positions, controls, optimization checked.')


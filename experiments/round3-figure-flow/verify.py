#!/usr/bin/env python3
"""Offline exact replay from saved numerical data without third-party modules."""
import math,re,json,random,itertools,hashlib,sys
from collections import Counter,defaultdict
from bisect import bisect_left,bisect_right
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(k):
    return json.loads((HERE/k).read_text())
def leaf(s):
    return int(re.match(r'^f(\d+)',s)[1])
def digest(p):
    return hashlib.sha256((HERE/p).read_bytes()).hexdigest()
def initial(c):
    q=Counter()
    for h,v in c.items():q[h[0]]+=v
    return q
def scorefun(train,secondary):
    one={k:initial(c) for k,c in train.items()}
    n={k:sum(c.values()) for k,c in train.items()}
    def lr(k,t):
        def p(u):
            return (one[u][t[0]]+.5)/(n[u]+13)
        def q(u):
            return (train[u].get(t,0)+.25)/(n[u]+.25*26*27)
        m=math.log2(p(k)/p('I'))
        if not secondary:return m
        return .5*(m+math.log2(q(k)/q('I')))
    return lr
def bootidx(n):
    rng=random.Random(924720)
    for _ in range(5000):
        yield [rng.randrange(n) for _ in range(n)]
def pct(v):
    v=sorted(v)
    if not v:return [None,None]
    def f(p):
        x=p*(len(v)-1);l=int(x);r=x-l
        return round(v[l]*(1-r)+v[min(l+1,len(v)-1)]*r,6)
    return [f(.025),f(.975)]
def auc(x,y):
    s=sorted(y)
    return .5*sum(bisect_left(s,z)+bisect_right(s,z) for z in x)/(len(x)*len(y)) if x and y else None
def frac(q):
    return float(q>0)+.5*float(q==0)
def target(rows,lr):
    if not rows:return {'n':0}
    basis=defaultdict(Counter);left=[];inside=[];right=[]
    counts=[Counter() for j in range(3)]
    for loc,v in sorted(rows.items()):
        d=basis[leaf(loc)];xs=v['prefixes']
        for j,t in enumerate(xs):counts[j][t[0]]+=1
        b,r,i=[lr('B',t) for t in xs];lb,lr_,li=[lr('L',t) for t in xs]
        left.append(b);right.append(r);inside.append(i)
        top=max(b,r,i);ties=sum(z==top for z in (b,r,i))
        d.update(n=1,B_I=b-i,R_I=r-i,B_R=b-r,L_R_I=lr_-li,L_B_I=lb-li,
                 paired_B_I=frac(b-i),paired_B_R=frac(b-r),paired_R_I=frac(r-i),
                 win_B=int(b==top)/ties,win_R=int(r==top)/ties,win_I=int(i==top)/ties)
    v=[basis[k] for k in sorted(basis)]
    terms=list(v[0]);del terms[terms.index('n')]
    def stats(z):
        n=sum(u['n'] for u in z)
        return [sum(u[t] for u in z)/n for t in terms]
    boot=list(zip(*(stats([v[i] for i in ii]) for ii in bootidx(len(v)))))
    m={k:{'mean':round(s,6),'interval':pct(g),'leaves_positive':sum(x[k]>0 for x in v)} for k,s,g in zip(terms,stats(v),boot)}
    A={k:round(auc(u,v),6) for k,u,v in [('B_I',left,inside),('B_R',left,right),('R_I',right,inside)]}
    return dict(n=len(rows),leaves=len(v),pages=len({l.split('.')[0] for l in rows}),
                AUC=A,positive_control=A['B_I']>=.60 and m['B_I']['mean']>0,
                values=m,initials=dict(zip('BRI',counts)))
def labeltest(data,lr,kinds):
    x=defaultdict(list);y=defaultdict(list)
    for p,d in sorted(data.items()):
        j=leaf(p)
        for k,c in d.items():
            if k!='I' and k not in kinds:continue
            dst=x if k!='I' else y
            dst[j].extend(lr('L',t) for t,n in c.items() for _ in range(n))
    cs=sorted(set(x)|set(y));v=[]
    for f in cs:
        v.append((sum(x[f]),len(x[f]),sum(y[f]),len(y[f])))
    xx=sum(x.values(),[]);yy=sum(y.values(),[])
    def diff(idx):
        a,b,c,d=map(sum,zip(*(v[j] for j in idx)))
        return a/b-c/d if b*d else None
    u=diff(range(len(cs)));A=auc(xx,yy)
    b=[r for ii in bootidx(len(cs)) if (r:=diff(ii)) is not None]
    return dict(n_L=len(xx),n_I=len(yy),leaves=cs,AUC=round(A,6) if A is not None else None,
                mean=round(u,6) if u is not None else None,interval=pct(b),available_draws=len(b),
                positive_control=A is not None and A>=.6 and u>0,
                by_leaf={k:dict(n_L=len(x[k]),n_I=len(y[k]),AUC=round(auc(x[k],y[k]),6) if len(x[k])*len(y[k]) else None) for k in cs})
def evaluate(data):
    H=data['herbal_other'];main=data['main']['rows']
    panels={'main':main,'consensus':{k:v for k,v in main.items() if v['IT'] and v['RF']},
            'vertical_30':{k:v for k,v in main.items() if abs(v['dy'])<=30},
            'no_map_text':data['without_reading_agreement']['rows']}
    result={'training_n':{k:sum(c.values()) for k,c in data['training'].items()},
            'training_leaves':sorted(set(map(leaf,data['train_rows']))),
            'training_initials':{k:initial(c) for k,c in data['training'].items()},
            'labels_train_leaves':sorted(set(map(leaf,data['train_labels'])))}
    for secondary in [False,True]:
        lr=scorefun(data['training'],secondary);t={}
        for k,r in panels.items():
            t[k]=target(r,lr)
        t['label_controls']={k:labeltest(data['label_controls'],lr,j) for k,j in [('all',['Lf','Lc']),('Lf',['Lf']),('Lc',['Lc'])]}
        t['herbal_loci']={k:{'kind':v['kind'],'B_I':round(lr('B',v['prefix']),6),'L_I':round(lr('L',v['prefix']),6)} for k,v in H.items() if v['prefix']}
        result['sensitivity' if secondary else 'primary']=t
    return result
def precheck(c):
    assert digest('PLAN.md')=='a40e459daa386490a65d4c63f076d6910d922c8ac633c830d5d5351702313727'
    assert digest('ANALYSIS.md')=='c00df9d90ec517953f29d0db79fb6f85e4b7bcfa8bd1cbfddf80a287a01a997b'
    assert digest('decisions.json')=='21500b1119819006df9711a1a6b07909f26ff09264f696b08ae36b27f9e30373'
    d=read('candidates.json');A=read('decisions.json');H=read('inspected.json')
    assert len(d)==28 and set(d)==set(A)==set(H)
    assert len(read('marginal_links.json'))==4
    assert sum(pg.get('raw_gaps',0) for pg in d.values())==c['gaps']['raw_gaps']==282
    assert len(c['train_rows'])==sum(c['training']['B'].values())
    assert len(c['train_labels'])==sum(c['training']['L'].values())
    assert not (set(map(leaf,c['train_rows']))&set(c['holdout_herbal_leaves']))
    assert not (set(map(leaf,c['train_labels']))&set(map(leaf,c['label_controls'])))
    for k in ['main','without_reading_agreement']:
        s=c[k]
        assert sum(s['excluded_rows'].values())+len(s['rows'])==c['raw_rows']==235
        for loc,v in s['rows'].items():
            p=loc.split('.')[0];b,r,i=v['positions'];assert b==1 and r!=i and i>1 and r>1 and p!='f49v'
            g=next(g for g in d[p]['candidates'] if g['name']==loc+'w'+str(r))
            assert g['name'].split('.')[1] not in A[p][1] and v['width']==g['stop']-g['start']>=40
            assert k!='main' or g['agreement']
            assert v['dy']==g['bounds'][1][3]-g['bounds'][0][3]
            assert all(re.fullmatch(r'[a-z][a-z$]',p) for p in v['prefixes'])
    assert set(c['main']['rows'])<=set(c['without_reading_agreement']['rows'])
if __name__=='__main__':
    c=read('counts.json');precheck(c);r=evaluate(c)
    if '--write' in sys.argv:
        (HERE/'results.json').write_text(json.dumps(r,indent=1,sort_keys=True)+'\n')
    assert json.loads(json.dumps(r))==read('results.json')
    print(r['training_n'])
    for j in ('primary','sensitivity'):
        print(j)
        for k in ('main','consensus','vertical_30','no_map_text'):
            d=r[j][k];print(k,d['n'],d.get('leaves'),d.get('AUC'))
            if d['n']:
                m=d['values'];print([(t,m[t]['mean'],m[t]['interval']) for t in ['B_I','R_I','B_R','L_R_I','win_B']])
        print(r[j]['label_controls']['all'])
    print('OK: geometry and frozen criteria checked; statistics reproduced.')


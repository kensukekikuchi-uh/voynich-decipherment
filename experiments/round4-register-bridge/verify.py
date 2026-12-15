"""Independent audit from JSON (no dependencies). Optional additional checks against pinned inputs."""
from pathlib import Path
import json,math,itertools,sys
from fractions import Fraction as Fr
from collections import Counter,defaultdict
from statistics import median
base=Path(__file__).resolve().parent
def read(n):return json.loads((base/n).read_text())
def single(a,b):
    # Deliberately different from bridge.near().
    if len(a)==len(b):return [x==y for x,y in zip(a,b)].count(False)==1
    if len(a)>len(b):a,b=b,a
    return len(a)+1==len(b)and any(a==b[:i]+b[i+1:] for i in range(len(b)))
def rebuild(r,mode,omit=''):
    keys=[d['key'] for d in r];sz=len(r);M=[[Fr()for _ in r]for _ in r]
    for i,d in enumerate(r):
        labels=d['queries']
        assert len({z['query']for z in labels})==len(labels)
        for z in labels:
            word=z['query'];assert len(word)>=5
            if word==omit:continue
            scores=defaultdict(int);eq=set();nn=set()
            for where,info in z['hits'].items():
                j=keys.index(where)
                if info['near']:
                    assert all(single(word,x['word'])and x['count']>=1 for x in info['near'])
                    nn.add(j)
                    if mode!='exact':scores[j]=1
                if info['exact']:
                    assert word==info['exact']['word']and info['exact']['count']>=1
                    eq.add(j)
                    if mode!='near':scores[j]=2
            assert sorted(eq)==z['exact']and sorted(nn)==z['near']
            for j,v in scores.items():M[i][j]+=Fr(v,sum(scores.values())*len(labels))
    return M
def direct(rs,m,truth,labels_only=False,drop_leaf=None):
    blocks=defaultdict(list)
    for i,d in enumerate(rs):
        if drop_leaf is not None and d['key'][:-1]==drop_leaf:continue
        if not labels_only or d['queries']:blocks[d['block']].append(i)
    # Independent meet-in-the-middle count. Do not use bridge.test convolution.
    scale=math.lcm(*(x.denominator for row in m for x in row))
    R=[[int(x*scale)for x in row]for row in m]
    h=sum(R[i][i]for B in blocks.values()for i in B)
    lists=[[sum(R[i][j]for i,j in zip(I,p))for p in itertools.permutations(I)]for I in blocks.values()]
    u=len(lists)//2
    left=Counter(sum(z)for z in itertools.product(*lists[:u]));right=Counter(sum(z)for z in itertools.product(*lists[u:]))
    upper=sum(x*y for a,x in left.items()for b,y in right.items()if a+b>=h)
    total=sum(left.values())*sum(right.values())
    assert (upper,total)==(truth['ge'],truth['n'])
    assert upper/total==truth['p_upper']and h/scale==truth['observed']
    mx=sum(Fr(sum(s),len(s))for s in lists)/scale
    assert float(mx)==truth['expected']
def validate(d):
    records=d['records']
    for mode in ['primary','near','exact']:
        m=rebuild(records,mode);published=d[mode]['test']
        assert [[str(k)for k in row]for row in m]==published['score_matrix']
        direct(records,m,published)
        if mode=='primary' and 'labelled_only'in d:direct(records,m,d['labelled_only'],True)
def verify():
    p=read('paired.json');v=read('positions.json');audit=read('audit.json');plants=read('planted.json')
    for k in ['foreign','vernacular']:validate(p[k])
    a=p['foreign']['records'];b=p['vernacular']['records']
    assert [v['key']for v in a]==[v['key']for v in b]and len(a)==19
    gain=[[y-x for x,y in zip(r,s)]for r,s in zip(rebuild(a,'primary'),rebuild(b,'primary'))]
    direct(b,gain,p['gain'])
    assert sum(row[i]>0 for i,row in enumerate(gain))==12
    for k,c in v.items():
        validate(c)
        for name,cond in [('all_faces',False),('labelled_faces',True)]:
            row=audit[name]
            for mode in ('primary','near','exact'):
                obs=row['items'][k+'::'+mode]
                direct(c['records'],rebuild(c['records'],mode),
                   dict(ge=obs['exact_ge'],n=row['permutations'],p_upper=obs['p_raw'],observed=obs['score'],expected=obs['mean']),cond)
                assert obs['max12_ge']/row['permutations']==obs['p_max12']>=obs['p_raw']
    ref=v['ZL3b-n.txt']['records']
    for k,z in plants.items():
        direct(ref,[[Fr(x)for x in row]for row in z['test']['score_matrix']],z['test'])
    for key,recs in [('zl',ref),('agreed',audit['agreement_loci']['ordinary']),
                     ('agreed_incl_all_P',audit['agreement_loci']['all_paragraphs'])]:
        m=rebuild(recs,'exact');row=audit[key]
        direct(recs,m,row['original']);direct(recs,m,row['labelled'],True)
        for g,where in row.get('per_bifolium',{}).items():
            direct(recs,[[Fr()]*len(recs)if x['block']==g else z for x,z in zip(recs,m)],where)
        for leaf,where in row.get('per_leaf',{}).items():
            direct(recs,[[Fr()]*len(recs)if x['key'][:-1]==leaf else z for x,z in zip(recs,m)],where['source_only'])
            direct(recs,m,where['both'],drop_leaf=leaf)
        for term,where in row.get('per_form',{}).items():direct(recs,rebuild(recs,'exact',term),where)
    # Exception that otherwise creates the false impression that olkol is globally unique.
    for subset,ids in [('ordinary',['f82v']),('all_paragraphs',['f75v','f82v'])]:
        s=audit['agreement_loci'][subset];q=next(q for d in s for q in d['queries']if q['loc']=='f82v.46')
        assert q['query']=='olkol'and [s[i]['key']for i in q['exact']]==ids
    if len(sys.argv)>1:
        import bridge as impl
        D=Path(sys.argv[1]);G,_=impl.german(D)
        def confirm(records,docs):
            groups=defaultdict(set)
            for k,d in docs.items():
                for w in d['body']:groups[len(w)].add(w)
            for row in records:
                for q in row['queries']:
                    w=q['query'];size=len(w)
                    close={z for j in range(size-1,size+2)for z in groups[j]if single(z,w)}
                    for k,d in docs.items():
                        evidence=q['hits'].get(k,{})
                        assert (w in d['body'])==bool(evidence.get('exact'))
                        assert close.intersection(d['body'])=={y['word']for y in evidence.get('near',[])}
        for k in ['foreign','vernacular']:confirm(p[k]['records'],G)
        for k,d in v.items():
            docs,counts=impl.vms(D,impl.EDITION if k=='grouped' else k,k=='grouped')
            confirm(d['records'],docs)
        print('All candidate sets independently verified against source inventories.')
    print('PASS: exact rational scores, block assignments, sensitivity checks, and olkol counterexample.')
if __name__=='__main__':verify()

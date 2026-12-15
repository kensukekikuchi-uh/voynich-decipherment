"""Post-hoc, deliberately diagnostic. Retain the primary as defined in PLAN.md.
Use standard-library exact (integer and Fraction) arithmetic for all randomisations.
"""
from bridge import *
from functools import lru_cache
from operator import add
from bisect import bisect_left
def small(t):
    return {k:v for k,v in t.items()if k not in ('score_matrix','group_detail')}
def family(all_data,restricted):
    # Preserve the dependence of the four transcriptions/encodings by using
    # the VERY SAME permutations for all 12 scores. No estimated null parameters.
    rec=all_data[EDITION]['records'];catalog={};mapping=[];unit={}
    for key,sc in all_data.items():
        assert [(r['key'],r['block'],bool(r['queries']))for r in rec]==[(r['key'],r['block'],bool(r['queries']))for r in sc['records']]
        for name in ('primary','exact','near'):
            label=key+'::'+name
            m=[[Q(y)for y in row] for row in sc[name]['test']['score_matrix']]
            l=math.lcm(*(x.denominator for row in m for x in row))
            catalog[label]=a=[[int(y*l)for y in row]for row in m]
            unit[label]=l
            mapping.append((label,sc[name]['test']))
    groups=defaultdict(list)
    for j,r in enumerate(rec):
        if not restricted or r['queries']:groups[r['block']].append(j)
    cells=[];scale=1
    for name,ix in groups.items():
        rows=[i for i in ix if rec[i]['queries']]
        # Permutations of unused rows have identical scores under all codings.
        scale*=math.factorial(len(ix)-len(rows))
        ss=[tuple(sum(a[i][j]for i,j in zip(rows,per)) for a in catalog.values())
            for per in itertools.permutations(ix,len(rows))]
        if ix!=rows:
            orig=tuple(sum(a[i][i]for i in rows)for a in catalog.values())
            s0=ss.index(orig);ss[0],ss[s0]=ss[s0],ss[0]
        cells.append(ss)
    obs=[sum(row[i]for i,row in enumerate(a))for a in catalog.values()]
    assert obs==[sum(z)for z in zip(*(block[0] for block in cells))]
    N=math.prod(len(b) for b in cells)
    # Scores are integer in their own denominator. Standardise using the population
    # moments under all permitted, equally likely assignments.
    av=[];variances=[];functions=[]
    for j in range(len(obs)):
        mu=v=Q()
        for c in cells:
            a=Q(sum(x[j]for x in c),len(c));mu+=a
            v+=Q(sum(x[j]**2 for x in c),len(c))-a*a
        av.append(mu);variances.append(v)
        assert v>0
        # sign(z) z^2 is order-preserving and rational; use exact comparisons.
        @lru_cache(None)
        def zsq(x,mu=mu,v=v):
            t=x-mu
            return t*abs(t)/v
        functions.append(zsq)
    raw=[0]*len(obs);joint=Counter()
    for rowset in itertools.product(*cells):
        scores=[sum(z)for z in zip(*rowset)]
        for j,s in enumerate(scores):raw[j]+=s>=obs[j]
        joint[max(f(x)for f,x in zip(functions,scores))]+=1
    items={}
    for j,(key,src)in enumerate(mapping):
        score=obs[j]
        z2=functions[j](score)
        upper=sum(n for z,n in joint.items() if z>=z2)
        if not restricted:
            assert raw[j]*scale==src['ge']and N*scale==src['n']
        assert upper>=raw[j]
        items[key]=dict(score=score/unit[key],mean=float(av[j]/unit[key]),
            sd=math.sqrt(variances[j])/unit[key],z=math.copysign(math.sqrt(abs(z2)),z2),
            exact_ge=raw[j]*scale,p_raw=raw[j]/N,max12_ge=upper*scale,p_max12=upper/N,
            p_max12_times_two=min(1,2*upper/N),p_raw_times24=min(1,24*raw[j]/N))
    return dict(permutations=N*scale,distinct_active_assignments=N,expansion_factor=scale,items=items)
def agreed(D,all_p=False):
    corp=[]
    for f in IVTFF:
        docs,_=vms(D,f)
        if all_p:
            r=locs(D,EDITION);t=locs(D,f)
            for loc,(typ,src)in t.items():
                if loc not in r or r[loc][0] not in ('Pb','Pr')or not typ.startswith('P'):continue
                dest=docs[loc.split('.')[0]]
                for j,w in enumerate(line_words(src)):
                    if len(w)>=4:dest['body'][w].append((loc+'@'+str(j+1),''))
        corp.append(docs)
    final={}
    for key,d in corp[0].items():
        labels={x:q for x,q in d['labels'].items() if all(oth[key]['labels'].get(x)==q for oth in corp)}
        def anchored(other):
            return Counter((x,loc.split('@')[0])for x,occ in other[key]['body'].items()for loc,lem in occ)
        common=anchored(corp[0])
        for oth in corp[1:]:common&=anchored(oth)
        body=defaultdict(list)
        for (w,loc),n in common.items():body[w]+=[(loc,'')]*n
        final[key]=dict(group=d['group'],body=body,labels=labels)
    return rows(final,'vms')
def diag(rec,loo):
    M,counts=matrix(rec,'exact');base=test(M,rec)
    out=dict(counts=counts,original=small(base),labelled=small(test(M,rec,True)),
             group_detail=base['group_detail'])
    if not loo:return out
    out['per_bifolium']={};out['per_leaf']={};out['per_form']={}
    def damp(T):
        t=test(T,rec)
        return dict(**small(t),removed_observed=base['observed']-t['observed'],
         removed_advantage=(base['observed']-base['expected'])-(t['observed']-t['expected']))
    for g in sorted({r['block']for r in rec}):
        out['per_bifolium'][g]=damp([row if r['block']!=g else [Q()]*len(rec)for row,r in zip(M,rec)])
    for leaf in sorted({r['key'][:-1]for r in rec}):
        ix=[i for i,r in enumerate(rec)if r['key'][:-1]!=leaf]
        source=[row if i in ix else [Q()]*len(rec)for i,row in enumerate(M)]
        sub=[[M[i][j]for j in ix] for i in ix]
        out['per_leaf'][leaf]=dict(source_only=damp(source),both=small(test(sub,[rec[i]for i in ix])))
    for q in sorted({r['query']for a in rec for r in a['queries']}):
        sub=[row[:]for row in M]
        for i,r in enumerate(rec):
            for z in r['queries']:
                if z['query']!=q:continue
                for j in z['exact']:sub[i][j]-=Q(1,len(z['exact'])*len(r['queries']))
        out['per_form'][q]=damp(sub)
    return out
def context(D):
    file=check(D/EDITION,IVTFF[EDITION])
    tag=[line for line in file.read_text('latin1').splitlines()if re.match(r'^<f(?:7[5-9]|8[0-4])[rv]>',line)]
    assert len(tag)==20 and all(all(v in s for v in ('$Q=M','$H=2','$L=B'))for s in tag)
    return dict(total=len(tag),headers=dict(quire='M',hand='2',class_='B'))
def main(D):
    data=json.loads((HOME/'positions.json').read_text())
    ans=dict(headers=context(D),all_faces=family(data,False),labelled_faces=family(data,True))
    for key in ['all_faces','labelled_faces']:
        temp=ans[key]
        print(key,temp['permutations'],temp['distinct_active_assignments'])
        for k,v in temp['items'].items():
            if '::exact' in k:print(k,*(round(v[t],6)for t in ('p_raw','p_max12','p_max12_times_two','p_raw_times24')))
    cons=agreed(D);incl=agreed(D,True)
    for k,r in [('zl',data[EDITION]['records']),('agreed',cons),('agreed_incl_all_P',incl)]:
        val=diag(r,k!='agreed_incl_all_P');ans[k]=val
        print(k,val['counts'],val['original'],val['labelled'])
        for cat in ('per_leaf','per_form','per_bifolium'):
            if cat not in val:continue
            sels={x:z.get('source_only',z)for x,z in val[cat].items()}
            print(cat,'max leverage',max(sels,key=lambda x:sels[x]['removed_advantage']),max(z['removed_advantage']for z in sels.values()),'p range',min(z['p_upper']for z in sels.values()),max(z['p_upper']for z in sels.values()))
    ans['agreement_loci']=dict(ordinary=cons,all_paragraphs=incl)
    write(HOME/'audit.json',ans)
if __name__=='__main__':main(Path(sys.argv[1]))

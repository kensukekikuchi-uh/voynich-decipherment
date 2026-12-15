"""One matched editorial heading control; max-statistic over all plausible single onsets.
See CONTROL.md. Requires probe.py results, same public inputs plus ReF F120.
"""
from probe import *
from frames import de_sections
from fetch import GERMAN
from scipy.stats import binom,binomtest
import math,numpy as np
def first_ix(rows):
    out=defaultdict(list)
    for loc,(gp,row)in rows.items():
        a,b=row[:2];assert a and b
        out[(a,b)].append(('',loc,1,gp))
        if len(a)>1:out[(a[1:],b)].append((a[0],loc,1,gp))
    return out
def get_seq(D,file):
    base=vms(D/'ZL3b-n.txt')[0];vals=load(D,file);pool={};heads={};targets={}
    for typ,key in [('Q20_all','Q20'),('otherB','otherB')]:
        fit,test,split=assign(base[typ],key)
        eligible={r.key for r in base[key]if len(r.words)>=15}
        for r in fit:
            for loc in dict.fromkeys(r.lines):
                if loc in vals:pool[loc]=(r.groups[0],vals[loc])
            w=vals.get(r.key,())
            if r.key in eligible and len(w)>=2 and w[0] and w[1]:heads[r.key]=(r.groups[0],w)
        for r in test:
            if r.key not in eligible:continue
            w=vals.get(r.key,())
            if len(w)<2 or len(w[0])<=1 or not w[1]or w[0][0]not in ('p','t'):continue
            assert r.key not in pool and r.groups[0]not in {g for g,v in pool.values()}
            targets.setdefault((key,w[0][0]),[]).append((r.key,r.groups[0],(w[0][1:],w[1])))
    body,n=library(pool)
    return {'body':(body,n),'head':(first_ix(heads),len(heads))},targets
def norm(w):
    return 'i'+w[1:] if w.startswith('j') else w
def german(D):
    check(D/'F120.xml',GERMAN['F120.xml'])
    sections,metadata=de_sections(D,'F120');tr,te,groups=assign(sections,'F120')
    opens=lambda r:len(r.words)>=15 and r.lines[0]==r.lines[1]
    heads={r.key:(r.groups,(norm(r.words[0]),r.words[1]))for r in tr if opens(r)}
    interior=defaultdict(list);n=0
    for r in tr:
        for j in range(1,len(r.words)-1):
            if r.lines[j-1]!=r.lines[j] or r.lines[j]!=r.lines[j+1]:continue
            a,b=norm(r.words[j]),r.words[j+1]
            for init,rest in [('',a),(a[0],a[1:])]:
                if rest:interior[(rest,b)].append((init,r.key,j+1,r.groups))
            n+=1
    targets=[r for r in te if len(r.words)>=15 and norm(r.words[0])=='item']
    evidence={}
    for condition,(index,count)in {'body':(interior,n),'head':(first_ix(heads),len(heads))}.items():
        rows=[]
        for r in targets:
            if not opens(r):continue
            key=(norm(r.words[0])[1:],r.words[1])
            assert not any(set(group)&set(r.groups)for _,_,_,group in index.get(key,[]))
            row=resolve(index,r.key,r.groups[0],key)
            rows.append(row)
        sc=stats(rows,'i')
        evidence[condition]=dict(available=count,score=sc,records=rows)
    return dict(meta=metadata,ngroups=len(groups['groups']),fit_passages=sum(len(r.words)>=15 for r in tr),
                test_passages=sum(len(r.words)>=15 for r in te),item_or_jtem=len(targets),
                spanning_items=[r.key for r in targets if not opens(r)],comparison=evidence)
def powers(base):
    params={};train_test=1.
    for name in ['fit','test']:
        observed=base[name]['observed'];n=observed['n']
        r=base[name]['known_delete_control']
        x,m=r['success'],r['n'];lo,hi=binomtest(x,m).proportion_ci(confidence_level=.95,method='exact')
        cutoff=3 if name=='fit'else max(5,math.ceil(n*.1))
        p=x/m;upper=float(binom.sf(cutoff-1,n,p))
        params[name]=dict(control_correct=x,control_total=m,interval=[float(lo),float(hi)],assumed=p,minimum=cutoff,n=n,reach_count=upper)
        train_test*=upper
    return dict(phases=params,both_at_assumed_rate=train_test)
def exactvote(index,ctx):
    edits={c for c,_,_,g in index.get(ctx,())}
    if len(edits)!=1:return -1
    v=next(iter(edits))
    return ord(v)-96 if v else 0
def permutation(idx,rows,seed):
    B=49999
    rng=np.random.default_rng(seed)
    valid=[(a,key)for _,a,key in rows];N=len(valid)
    assert N>0
    m=np.array([[exactvote(idx,(a[0],b[1]))for grp2,b in valid]for grp1,a in valid],dtype=np.int8)
    assert (m>=-1).all() and (m<=26).all()
    a=m.diagonal();obs=int(np.bincount(a+1,minlength=28)[1:].max(initial=0))
    assert obs==max(Counter(int(z)for z in a if z>=0).values(),default=0)
    groups=defaultdict(list)
    for j,(gp,_)in enumerate(valid):groups[gp].append(j)
    # Permute only the second word, not the bifolium or the first-lexeme remainder.
    mat=np.broadcast_to(np.arange(N,dtype=np.int16),(B,N)).copy()
    movable=0;gens=0
    for g,js in groups.items():
        movable+=sum(len(set(m[i,js]))>1 for i in js)
        if len({valid[t][1][1]for t in js})>1:gens+=len(js)
        mat[:,js]=rng.permuted(mat[:,js],axis=1)
    votes=m[np.arange(N),mat]
    assert not set(np.unique(votes))-set(np.unique(m))
    # Bin zero is the no-unique-vote category, never a valid candidate.
    hist=np.bincount((votes+1+np.arange(B,dtype=np.int32)[:,None]*28).ravel(),minlength=B*28).reshape(B,28)
    null=hist[:,1:].max(1)
    p=(1+int((null>=obs).sum()))/(1+B)
    return dict(B=B,seed=seed,n=N,group_sizes={k:len(v)for k,v in sorted(groups.items())},second_can_change=gens,
          vote_can_change=movable,max_votes=obs,mean_random_max=float(null.mean()),p_max=p,bonferroni_24=min(1.,24*p))
def run(D):
    baseline=json.loads((HERE/'results.json').read_text())
    out={'F120':german(D),'search':{},'power':{}};count=0
    for f in IVTFF:
        dictionaries,table=get_seq(D,f)
        for h in ('p','t'):
            out['power'][f+' '+h]=powers(baseline[f][h])
            for cls in ('Q20','otherB'):
                data=table[(cls,h)];base=baseline[f][h]['test' if cls=='Q20' else 'otherB_test']
                for position,(ix,n) in dictionaries.items():
                    for loc,group,key in data:
                        assert not any(g==group for _,_,_,g in ix.get(key,()))
                    rows=[resolve(ix,loc,group,key)for loc,group,key in data]
                    rs=stats(rows,base['observed']['choice'])
                    if position=='body':
                        assert n==baseline[f]['donor_pairs'] and rs==base['observed']
                        assert all(row['id']==record['id'] and record['hits']==[list(h)for h in row['hits']]for row,record in zip(rows,base['records']))
                    perm=permutation(ix,data,246081+count)
                    assert perm['max_votes']==max(rs['votes'].values(),default=0)
                    key=' '.join((f,h,cls,position))
                    item={'pairs':n,'summary':rs,'permutation':perm}
                    if position=='head':item['records']=rows
                    out['search'][key]=item
                    count+=1
    assert count==24
    print('F120',out['F120']['item_or_jtem'],len(out['F120']['spanning_items']),[(k,v['available'],v['score']) for k,v in out['F120']['comparison'].items()])
    print('min corrected',min((r['permutation']['bonferroni_24'],k)for k,r in out['search'].items()))
    print('ZL p',out['power']['ZL3b-n.txt p'])
    for k,y in out['search'].items():
        if k.startswith('ZL3b'):print(k,y['pairs'],y['summary']['votes'],round(y['permutation']['p_max'],4))
    write(HERE/'audit.json',out)
if __name__=='__main__':run(Path(sys.argv[1]))

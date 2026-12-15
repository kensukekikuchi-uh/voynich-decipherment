"""True lexical repeats use alternating spelling aliases; graphic repeats do not."""
from core import *
import random
def canonical(frames,p):
    labels={};dec={};seq=[];repeat=0;expected=[]
    for r in frames:
        vec=[];i=0;prev='';orig=[]
        for j,slot in enumerate(r.words):
            w=next(p)
            if not slot:
                vec.append('');orig.append('');prev='';i=0;continue
            same=(w==prev and j and r.marks[j-1]=='.');repeat+=int(bool(same))
            i=(i^1)if same else 0;prev=w;orig.append(w)
            if (w,i)not in labels:
                z=code(f'alias-v1|{w}|{i}')
                assert z not in dec;labels[w,i]=z;dec[z]=w
            vec.append(labels[w,i])
        seq.append(replace(r,words=tuple(vec)));expected.append(tuple(orig))
    assert all(not(c and c==v and gap=='.')for r in seq for c,v,gap in zip(r.words,r.words[1:],r.marks))
    return seq,dec,expected,repeat
def truth_table(codes,seed):
    def val(z):
        t=int(code(f'duration-v1|{seed}|{z}'),16)%512
        return 3 if t==0 else 2 if t<=7 else 1
    return {c:val(c)for c in codes}
def generate(seq,dec,plain,seed,group,origin):
    active=truth_table(dec,seed);rng=random.Random(int(code(f'repeat-null-v1|{seed}|{group}|{origin}'),16))
    full=[];fake=[]
    for row in seq:
        ds=[active.get(c,1)for c in row.words]
        mixed=[d for d,v in zip(ds,row.words)if v];rng.shuffle(mixed)
        it=iter(mixed);null=[next(it)if c else 1 for c in row.words]
        assert sorted(null)==sorted(ds)
        full.append(inflate(row,ds));fake.append(inflate(row,null))
    res={}
    for label,pages in [('fixed',full),('permuted',fake)]:
        decoded,dur,events=collapse(pages);assert decoded==seq
        assert [tuple(dec.get(x,'')for x in r.words)for r in decoded]==plain
        if label=='fixed':
            for original,raw in zip(decoded,pages):
                assert inflate(original,[active.get(c,1)for c in original.words])==raw
        model=fit(events)
        if label=='fixed':
            assert model['all_table_min']==model['ambiguous_codes']==0
            assert model['predict']['known']['fp']==model['predict']['known']['fn']==0
            assert model['whole']['known']['n']==model['whole']['known']['matches']
        res[label]=dict(known=model['predict']['known'],all=model['predict']['all'],
                 all_table_min=model['all_table_min'],ambiguous_codes=model['ambiguous_codes'],
                 inputs=model['A']['slots']+model['B']['slots'],base_visible=len(events),
                 novel=model['predict']['novel'],A_codes=model['A_codes'])
    return res
def run_group(G):
    zone,rs,corpus,prior=G
    base,_,_=collapse(rs)
    quota=sum(len(r.words)for r in base);allout={}
    for origin in sorted(prior):
        at=prior[origin][0]['start0']
        words=corpus[origin][at:at+quota];assert len(words)==quota
        seq,dec,plain,repeat=canonical(base,iter(words))
        check=code(' '.join(words))
        out=[generate(seq,dec,plain,seed,zone,origin)for seed in range(32)]
        allout[origin]=dict(runs=out,prefix0=at,quantity=quota,ids=check,true_lexical_repeats=repeat)
        print(zone,origin,'lexical repeats',repeat,flush=True)
    return zone,allout
def summary(x):
    report={}
    for z,data in x.items():
        res=report[z]=dict(lexical_repeats_once=sum(a['true_lexical_repeats']for a in data.values()))
        for arm in ('fixed','permuted'):
            vals=[q[arm]for rec in data.values()for q in rec['runs']]
            label=res[arm]=dict(total=len(vals),contradictions=sum(r['all_table_min']>0 for r in vals),
                  trials_known_positive=sum(r['known']['tp']+r['known']['fn']>0 for r in vals),
                  trials_known_error=sum(r['known']['fp']+r['known']['fn']>0 for r in vals),
                  min_exception_range=[f(r['all_table_min']for r in vals)for f in(min,max)])
            label.update(**{sub:{k:sum(v[sub][k]for v in vals)for k in ('tp','fp','fn','tn','n')}for sub in ('known','novel','all')})
            label.update({k:sum(r[k]for r in vals)for k in ('inputs','base_visible')})
    return report
def main():
    import multiprocessing as mp
    corp,files=source.corpus();m=prepare()
    assert source.manifest(corp,files,m)==source.fetch('masks.json')
    prior=json.loads(gzip.decompress((W/'all.json.gz').read_bytes()))
    jobs=[(z,frame(m['ZL'])[z],corp,prior['ZL'][z]['results'])for z in ('M','T')]
    with mp.Pool(2)as pool:x=dict(pool.map(run_group,jobs))
    write('simulation.json.gz',x,True)
    out=summary(x);write('simulations.json',out);print(out,flush=True)
if __name__=='__main__':main()


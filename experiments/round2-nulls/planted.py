"""Positive and matched orderless negative; never reuse the hidden key for fitting."""
from fixed import *
from dataclasses import replace
from image_units import metadata
def planted(lang):
    text=control_text(lang)[140000:].replace('x','cs').replace('y','i').replace('z','s')
    mark={'e':'x','t':'x','i':'y','p':'y','a':'z','g':'z'}
    seed=872016 if lang=='la'else 872105
    rng=random.Random(seed);alphabet=list(ALPH);rng.shuffle(alphabet)
    key=dict(zip(ALPH,alphabet))
    en={v:key[v]+key.get(mark.get(v),'')for v in set(text)}
    nulls=sorted([key[v]for v in 'xyz'])
    p=0;skips=0;data={};truth={};layouts={}
    for section,rr in split(take()).items():
        data[section]=[];truth[section]=[];x=[]
        for r in rr:
            while True:
                q=p;out=''
                while len(out)<len(r.raw):out+=en[text[q]];q+=1
                if len(out)==len(r.raw):break
                p+=1;skips+=1
            x.append(replace(r,raw=out));data[section].append(list(out))
            raw=list(text[p:q]);truth[section].append(raw)
            assert ''.join(key[t]for t in raw)==''.join(t for t in out if t not in nulls)
            p=q
        assert metadata(rr)==metadata(x)
        layouts[section]=metadata(x)['layout_hash']
    out={};negseed=seed+2048;neg=random.Random(negseed)
    for tag in ('positive','permuted'):
        stream={z:[v[:] for v in lines]for z,lines in data.items()}
        if tag=='permuted':
            for section,rows in stream.items():
                for chars,orig in zip(rows,data[section]):
                    neg.shuffle(chars);assert C.Counter(chars)==C.Counter(orig)
        a=explore(stream);fit=a['transfer']['herbal']['any']['mask']
        a.update(planted_nulls=nulls,seed=seed,shuffle_seed=negseed,layout_hash=layouts,skipped=skips,
            trained_unlimited_exact=(fit==nulls),known={})
        for section,rows in stream.items():
            v=material(rows,nulls,False)
            if tag=='positive':
                gold=plain_metric(truth[section],set())
                assert abs(gold['H']-v['H'])<1e-12 and gold['kept']==v['kept']
            a['known'][section]=v
        out[tag]=a;display(lang+' '+tag,a);print('planted',nulls,a['trained_unlimited_exact'],flush=True)
        reference.cache_clear()
    return out
if __name__=='__main__':
    lang=sys.argv[1];assert lang in ('la','it')
    write(D/('control_'+lang+'.json'),planted(lang))

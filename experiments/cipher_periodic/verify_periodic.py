"""Verify fixed-key evidence, re-encoding, plaintext recovery, phase loss and p-values without re-optimizing."""
from sensitivity import *
if not __debug__:raise SystemExit('Run without -O')
def run_one(x,data,truth,keys,m,e):
    tr=phase(data,'train');te=phase(data,'test')
    assert (len(tr),len(te))==(x['train_lines'],x['test_lines'])
    p=x['period'];k=np.asarray([[ALPH.index(y)for y in s]for s in x['keys']])
    assert k.shape==(p,A) and all(sorted(row)==list(range(A))for row in k)
    q=predict(te,k,m,e)
    q['glyph_phase']=empirical(tr,te,p)
    def cmp(a,b):
        if isinstance(a,dict):
            assert set(a)==set(b)
            for key in a:cmp(a[key],b[key])
        elif isinstance(a,list):
            assert len(a)==len(b)
            for left,right in zip(a,b):cmp(left,right)
        elif isinstance(a,float):assert abs(a-b)<1e-9,(a,b)
        else:assert a==b
    for key in q:cmp(q[key],x[key])
    i,g,pos,q,groups=rows_array(te)
    if truth is not None:
        assert x['planted_keys']==[''.join(ALPH[j]for j in row)for row in keys]
        assert (k[pos%p,g]==truth).sum()==x['heldout_correct']
        assert abs((k[pos%p,g]==truth).mean()-x['heldout_accuracy'])<1e-9
    return len(te)
if __name__=='__main__':
    for line in (HOME/'FROZEN.sha256').read_text().splitlines():
        h,f=line.split()
        assert sha(HOME/f)==h
    count=0
    for l in ('la','it'):
        m,e=lm(l),independent(l)
        r=json.loads((HOME/('periodic_'+l+'.json')).read_text())
        for tag,z in r.items():
            rows=take(z['src'])
            data,truth,keys=(rows,None,None) if z['case']=='real' else synthetic(rows,l,z['period'],z['case']=='random_reset')
            run_one(z,data,truth,keys,m,e);count+=1
        sr=json.loads((HOME/('periodic_sensitivity_'+l+'.json')).read_text())
        for tag,z in sr.items():
            rows=take('ZL')
            data,truth,keys,lang=control_variant(rows,l,z['period'],z['switched_pair'],z['mixed_languages'])
            assert dict(lang)==z['test_language_characters']
            run_one(z,data,truth,keys,m,e);count+=1
    assert count==42
    print('Verified 42 fixed-key runs: hashes, layouts, roundtrips, 3/4-gram losses, conditional rotations, controls.')


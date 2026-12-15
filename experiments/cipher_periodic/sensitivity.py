"""Additional power diagnostics after primary test; no changes to manuscript keys."""
from periodic import *
def control_variant(base,l,p,pair=None,mixed=False):
    seed=9443+p*101+(l=='it')
    gen=random.Random(seed);keys=[]
    for _ in range(p):
        perm=list(range(A));gen.shuffle(perm);keys.append(perm)
    if pair:
        a,b=[ALPH.index(x)for x in pair]
        alt=keys[0].copy();i,j=alt.index(a),alt.index(b);alt[i],alt[j]=alt[j],alt[i]
        keys=[keys[0],alt]+[keys[0].copy() for _ in range(p-2)]
    words={lang:control_text(lang)for lang in ['la','it']}
    pos=0;ret=[];test=[];langs=C.Counter()
    for pg,idx,c,lo,hi in base:
        is_other=mixed and int(hashlib.sha256((pg+':'+idx+':mix').encode()).hexdigest(),16)%4==0
        chosen=('it' if l=='la' else 'la') if is_other else l
        x=[ALPH.index(z) for z in words[chosen][pos:pos+len(c)]];pos+=len(c)
        assert len(x)==len(c)
        y=[keys[j%p].index(a)for j,a in enumerate(x)]
        inv_check(y)
        assert [keys[j%p][v]for j,v in enumerate(y)]==x
        ret.append((pg,idx,y,lo,hi))
        if D[pg]['phase']=='test':
            test.extend(x[lo:hi]);langs[chosen]+=hi-lo
    return ret,test,keys,langs
if __name__=='__main__':
    l=sys.argv[1];model=lm(l);ext=independent(l);result={}
    rows=take('ZL')
    for tag,p,pair,mix in [('mixed_2',2,None,True),('mixed_3',3,None,True),('ae',2,'ae',False),('nr',2,'nr',False),('qz',2,'qz',False)]:
        data,truth,keys,langs=control_variant(rows,l,p,pair,mix)
        z=check(data,p,model,ext,truth,keys)
        z.update(test_language_characters=langs,switched_pair=pair,mixed_languages=mix,period=p)
        result[tag]=z
        ck=z['test_unseen_lm4'];print(l,tag,z['heldout_accuracy'],ck['bits'],ck['gain_vs_other'],ck['bifolium']['phase_p'],z['improvement_over_period1_bpc4'],flush=True)
        write(HOME/('periodic_sensitivity_'+l+'.json'),result)


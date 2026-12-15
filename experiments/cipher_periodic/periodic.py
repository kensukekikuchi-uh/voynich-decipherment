"""Line-anchored polyalphabetic ciphers: independent 2-/3-phase bijections, not a plaintext claim.
Run from a working copy of the prior cipher/ directory, with homophone compiled and the inputs present.
"""
from pathlib import Path
import sys, os
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(Path.cwd()))
from cipher import *
from external import independent
from xml.etree import ElementTree as ET
assert sha(HOME/'prereg.txt')=='0607dfcb1b91f1ba7c0c988c640c9898258fe794a23c895e9d61d2a330b77c55'
assert sha(HOME/'aeneid.xml')=='91a1882ad5c348c86120f5af374d38f2e35a18c044e077323ebb5aaa885dd09b'
ABC=('ckh','cth','cph','cfh','ch','sh')+tuple('dseayqoirlnmfpktg')
assert len(ABC)==A
def graphemes(w):
    return re.findall('c[kptf]h|ch|sh|.',w)
def inv_check(seq):
    s=''.join(ABC[g]for g in seq)
    assert tuple(ABC.index(x)for x in graphemes(s))==tuple(seq)
def take(source):
    ret=[]
    for pg,idx,t,ws in read(source):
        if not t.startswith('P') or len(ws)<4 or '?' in ws:continue
        vs=[graphemes(w)for w in ws]
        if not all(g in ABC for w in vs for g in w):continue
        assert [''.join(w)for w in vs]==ws
        seq=tuple(ABC.index(g)for w in vs for g in w)
        inv_check(seq)
        lo,hi=len(vs[0]),len(seq)-len(vs[-1])
        ret.append((pg,idx,seq,lo,hi))
    return ret
@lru_cache(None)
def control_text(l):
    if l=='la':
        doc=ET.parse(HOME/'aeneid.xml')
        return norm(''.join(''.join(x.itertext())for x in doc.findall('.//{*}l')))
    return norm(Path('input/examples/divina_commedia.txt').read_text())
def synthetic(rows,l,period,randomized=False):
    # Generate a cipher with known reversible alphabet assignments using the identical line layout.
    seed=9443+period*101+(l=='it')
    rng=random.Random(seed);offsets=random.Random(seed+711)
    keys=[]
    for _ in range(period):
        p=list(range(A));rng.shuffle(p);keys.append(p)
    s=control_text(l);pos=0;encoded=[];truth=[]
    for pg,idx,c,lo,hi in rows:
        a=[ALPH.index(z)for z in s[pos:pos+len(c)]];pos+=len(c)
        h=offsets.randrange(period)if randomized else 0
        assert len(a)==len(c)
        y=[keys[(i+h)%period].index(x)for i,x in enumerate(a)]
        inv_check(y)
        assert [keys[(i+h)%period][z] for i,z in enumerate(y)]==a
        encoded.append((pg,idx,y,lo,hi))
        if D[pg]['phase']=='test':truth.extend(a[lo:hi])
    return encoded,truth,keys
def terms(rows,p):
    cnt=C.Counter()
    for pg,idx,seq,a,b in rows:
        j=k=-1
        for pos in range(a,b):
            t=(pos%p)*A+seq[pos]
            cnt[t,-1,-1]+=1
            if k>=0:cnt[k,t,-1]+=1
            if j>=0:cnt[j,k,t]+=1
            j,k=k,t
    return cnt
def fit(rows,p,model,starts=9):
    c=terms(rows,p); runseed=27616+p
    pieces=[f'{p*A} {p}']+[f'{j} {i}'for j in range(p)for i in range(A)]
    pieces+=[' '.join(map(str,layer.flatten()))for layer in model]
    pieces+=[str(len(c))]+['%d %d %d %d'%(*k,v)for k,v in sorted(c.items())]
    raw=subprocess.check_output(['./homophone',str(runseed),str(starts),str(8500*p),'0'],input=('\n'.join(pieces)+'\n').encode())
    ks=sorted([(float(row.split()[0]),row.split()[1]) for row in raw.decode().splitlines()],reverse=True)
    out=[np.asarray([ALPH.index(k)for k in key]).reshape(p,A)for _,key in ks]
    for k in out:
        assert all(sorted(row)==list(range(A)) for row in k)
    return out
def rows_array(rows):
    i=[];obs=[];phase=[];keep=[];q=[];group=[]
    labels=sorted({D[z[0]]['bifolium']for z in rows})
    for j,(pg,idx,c,a,b)in enumerate(rows):
        group.append(labels.index(D[pg]['bifolium']))
        for pos in range(a,b):
            i.append(j);obs.append(c[pos]);phase.append(pos);keep.append(pos-a>=3)
            if pos-a>=3:q.append(len(i)-1)
    return tuple(np.asarray(x,dtype=np.int32)for x in (i,obs,phase,q,group))
def comparison(values,group,n):
    # Lower loss is better. Offset 0 means line starts are correct; the others rotate each key.
    actual=values[:,0].sum()
    p=values.shape[1]
    out=dict(n=int(n),bits=float(actual/n),by_phase=[float(x/n)for x in values.sum(axis=0)])
    if p==1:return out
    out.update(gain_vs_other=float((values[:,1:].mean(axis=1).sum()-actual)/n))
    for key,mat in [('line',values),('bifolium',np.stack([np.bincount(group,weights=v)for v in values.T],1))]:
        ng=len(mat)
        rng=np.random.default_rng(725872)
        losses=(mat[np.arange(ng),rng.integers(p,size=(1999,ng))]).sum(axis=1)
        out[key]=dict(groups=ng,replicates=1999,phase_p=float((1+(losses<=actual+1e-7).sum())/2000),
                      null_mean_bpc=float(losses.mean()/n),lower5_bpc=float(np.quantile(losses,.05)/n))
    return out
def empirical(training,test,p):
    B=terms(training,p)
    x=np.asarray([[B.get((h*A+t,-1,-1),0)+.5 for t in range(A)]for h in range(p)])
    cost=-np.log2(x/x.sum(axis=1,keepdims=True))
    i,g,pos,q,group=rows_array(test)
    losses=np.stack([np.bincount(i,weights=cost[(pos+h)%p,g],minlength=len(test))for h in range(p)],1)
    return comparison(losses,group,len(g))
def predict(rows,key,model,external):
    p=len(key);i,g,pos,q,group=rows_array(rows)
    def outcomes(h):
        z=key[(pos+h)%p,g]
        # Exact inverse including all unscored positions checked below.
        a,b,c,d=[z[q-j]for j in (3,2,1,0)]
        return [np.bincount(i[q],weights=-loss,minlength=len(rows)) for loss in (model[2][b,c,d],external[3][a,b,c,d])]
    u,v=zip(*(outcomes(h)for h in range(p)))
    inverse=np.argsort(key,axis=1)
    for pg,idx,s,a,b in rows:
        phases=np.arange(len(s))%p
        d=key[phases,np.asarray(s)]
        assert np.all(inverse[phases,d]==s)
    return dict(test_fit_lm3=comparison(np.stack(u,1),group,len(q)),test_unseen_lm4=comparison(np.stack(v,1),group,len(q)))
def check(rows,p,model,external,truth=None,keys=None):
    tr=phase(rows,'train');te=phase(rows,'test');i,g,pos,q,groups=rows_array(te)
    allkeys=fit(tr,p,model)
    k=allkeys[0]
    cand=np.asarray([v[pos%p,g]for v in allkeys])
    paired=[float((a==b).mean())for a,b in itertools.combinations(cand,2)]
    out=predict(te,k,model,external)
    out['glyph_phase']=empirical(tr,te,p)
    out.update(train_lines=len(tr),test_lines=len(te),test_interior_chars=int(len(g)),
               keys=[''.join(ALPH[x] for x in row) for row in k],
               distinct_slots_vs_phase0=[int((x!=k[0]).sum()) for x in k[1:]],
               agreement_over_nine_starts=mean(paired),roundtrip_test_lines=len(te))
    if p>1:
        baseline=fit(tr,1,model)[0];v=predict(te,baseline,model,external)
        out['baseline1_bpc4']=v['test_unseen_lm4']['bits']
        out['improvement_over_period1_bpc4']=out['baseline1_bpc4']-out['test_unseen_lm4']['bits']
    if truth is not None:
        out.update(heldout_correct=int((cand[0]==truth).sum()),heldout_accuracy=float((cand[0]==truth).mean()),
                   planted_keys=[''.join(ALPH[x]for x in row)for row in keys])
    return out
if __name__=='__main__':
    l=sys.argv[1];model=lm(l);ext=independent(l);result={}
    for src in ['ZL','IT']:
        rows=take(src)
        for p in (1,2,3):
            for case in (('positive','real')if p==1 else ('positive','real','random_reset')):
                data=(rows,None,None)if case=='real' else synthetic(rows,l,p,case=='random_reset')
                z=check(data[0],p,model,ext,data[1],data[2])
                z.update(src=src,case=case,language=l,period=p)
                key=src+'_'+str(p)+'_'+case;result[key]=z
                ck=z['test_unseen_lm4'];print(l,key,z.get('heldout_accuracy'),z['test_interior_chars'],ck['bits'],ck.get('gain_vs_other'),z.get('improvement_over_period1_bpc4'),flush=True)
                write(HOME/('periodic_'+l+'.json'),result)


"""Use fixed folds from round2-abbreviation; audit incipit and graphic separation predictions."""
from pathlib import Path
import sys,gzip,json,numpy as np
HOME=Path(__file__).resolve().parent
sys.path.insert(0,str(HOME.parent/'round2-abbreviation'))
from frames import vms,assign,de_sections,cambridge,deblock
from prepare import getgroups,phases,check,write,ET,Counter,defaultdict,re
from fetch import IVTFF,CORPORA,GERMAN
from statistics import median
def major(tr,te):
    def one(n):
        a=Counter(' '.join(w[:n])for w in tr if len(w)>=n and all(w[:n]))
        b=Counter(' '.join(w[:n])for w in te if len(w)>=n and all(w[:n]))
        best=lambda c:min(c,key=lambda k:(-c[k],k))if c else None
        key=best(a);peak=best(b)
        return dict(fit_n=sum(a.values()),test_n=sum(b.values()),training_leader=key,
             in_training=a[key],in_test=b[key],test_max=peak,test_max_count=b[peak],
             test_types=len(b),test_hapax=sum(x==1 for x in b.values()))
    return {'first':one(1),'pair':one(2)}
def ppea(D,name):
    f='PPEA-'+name+'-text.xml';root=ET.parse(check(D/f,CORPORA[f][1]))
    def render(e):
        if e.tag in ('note','del','corr','reg','ref','supplied','rdg'):return ''
        if e.tag=='space':return ' '
        return (e.text or '')+''.join(render(x)+(x.tail or '')for x in e)
    p=None;arr=[];meta=Counter()
    for x in root.iter():
        if x.tag=='milestone'and x.get('unit')=='fol.':p=re.sub(r'[rv]$','',x.get('n'))
        if not p or x.tag!='l':continue
        s=render(x).lstrip()
        if not s.startswith('¶'):continue
        mark=next((h for h in x.iter('hi')if (h.text or '').strip()=='¶'),None)
        if mark is None:continue
        meta[mark.get('rend','?')]+=1
        seq=tuple(re.findall(r'[a-zþȝð]+|&',s[1:].lower()))
        if not seq:continue
        arr.append((p,seq))
    split=phases([p for p,w in arr],'PPEA-'+name+'-text')
    tr,te=([w for p,w in arr if split[p]==mode] for mode in ('fit','test'))
    return dict(marks=dict(meta),post_paraph=major(tr,te),distinct_following_initials=len(set(w[0][0]for w in te)))
def controls(D):
    out={'PPEA_F':ppea(D,'F'),'PPEA_L':ppea(D,'L')}
    check(D/'Cambridge.xml',CORPORA['Cambridge.xml'][1]);check(D/'F120.xml',GERMAN['F120.xml'])
    d,meta=cambridge(D)
    # The Cambridge examples are selected on appearance of a heading, not an independently sampled incidence.
    out['Cambridge']=dict(triggers=meta['triggers'],For=meta['trigger_For'])
    de,_=de_sections(D,'F120');train,test,_=assign(de,'F120')
    tr,te=([r.words for r in rows if len(r.words)>=15]for rows in (train,test))
    out['F120']=dict(independent_title_boundaries=major(tr,te),
                    initial_i_or_j=major([w for w in tr if w[0][:1]in ('i','j')],[w for w in te if w[0][:1]in ('i','j')]))
    return out
def desc(rs,mode='raw',band=False):
    key='bandgap'if band else 'gap'
    sep='bandsep'if band else 'separated'
    valid=[r for r in rs if r[mode]['valid']and key in r[mode]]
    if not valid:return dict(n=0,unusable=len(rs))
    fields=[r[mode]for r in valid]
    return dict(n=len(valid),unusable=len(rs)-len(valid),gap_ge_0525=sum(x[key]>=.525 for x in fields),clear=sum(x[sep]for x in fields),
      joint=sum(x['shared']for x in fields),zero=sum(x[key]==0 for x in fields),
      median_gap=median(x[key]for x in fields),median_extent_gap=median(r['extent_gap']for r in valid),
      extent_overlap=sum(r['extent_gap']<0 for r in valid),
      automatically_placed=sum(r['trust'][0]=='auto-placed'for r in valid),median_mask_dice=median(r['dice']for r in valid),
      zl_boundary=sum(r['zl']==1 for r in valid),it_boundary=sum(r['it']==1 for r in valid))
def geometry(rows,fit,test):
    lookup={r.key:r for r in fit+test};continuation=set(y for r in fit+test for y in r.lines if y!=r.key)
    folds={r.groups[0]:'fit'for r in fit}|{r.groups[0]:'test'for r in test}
    assert len(folds)==6
    pg=getgroups()
    result={};table={};matches={}
    for label,seq in [('fit',fit),('test',test)]:
        rl=[r for r in rows if folds[pg[r['loc'].split('.')[0]]['bifolium']]==label]
        cls={}
        for kind in ('inside','between'):
            cls[kind]=[r for r in rl if r['kind']==kind]
        for letter in ('p','t','other'):
            ok=lambda r:(r['chars'][0]==letter if letter!='other'else r['chars'][0]not in 'pt')
            cls['initial_'+letter]=[r for r in rl if r['kind']=='first'and r['loc']in lookup and ok(r)]
            cls['continuation_'+letter]=[r for r in rl if r['kind']=='first'and r['loc']in continuation and ok(r)]
        all_first={r['loc']:r for r in rl if r['kind']=='first'}
        for name,items in cls.items():
            if name.startswith('initial_'):
                for r in items:
                    init=lookup[r['loc']].words[0]
                    assert not init or init[0]==r['chars'][0]
            table[label,name]=items
        flag=lambda r:bool(r['raw']['valid']and r['raw']['separated'])
        eligible=[r for r in seq if r.words and r.words[0].startswith('p')]
        selected=[r for r in eligible if r.key in all_first and flag(all_first[r.key])]
        matches[label]=selected
        result[label]={
          'details':{key:{('band_' if band else '')+mode:desc(lst,mode,band) for band in [False,True]for mode in ('raw','light','dark')}for key,lst in cls.items()},
          'p_initials':len(eligible),'p_coverage_missing':[r.key for r in eligible if r.key not in all_first],
          'p_separable':[r.key for r in selected],
          'p_each_bifolium':{g:desc([r for r in cls['initial_p']if pg[r['loc'].split('.')[0]]['bifolium']==g])for g in sorted(folds)if folds[g]==label},
          'p_initial_second':dict(Counter(r['chars'][1]for r in cls['initial_p'])),
          'p_tested_loci':[r['loc']for r in cls['initial_p']]}
    return result,matches
def replace_initial(seq,x):
    w=seq[0]
    a=x+w[1:]
    return (a,)+seq[1:] if a else seq[1:]
def lex_transform(fit,test):
    lex=Counter(w for r in fit for w in r.words[5:-5]if w)
    prev={k for k,v in lex.items() if v>=2}
    outs={'interior_tokens':sum(lex.values()),'types_at_least_twice':len(prev)}
    for letter in ('p','t'):
        tr,te=([r.words for r in s if r.words[0].startswith(letter)and len(r.words[0])>=2]for s in (fit,test))
        z={}
        for x in ['p','t','k','']:
            a,b=([replace_initial(w,x)for w in seq]for seq in (tr,te))
            z[x or 'delete']=dict(train_n=len(a),train_interior_hits=sum(w[0]in prev for w in a),
                   test_n=len(b),test_interior_hits=sum(w[0]in prev for w in b),incipits=major(a,b))
        sel=min(z,key=lambda k:(-z[k]['train_interior_hits'],k))
        outs[letter]=dict(results=z,train_choice=sel)
    # Test p vs t remainder specificity after applying the SAME x to each. Hold group and length bin fixed.
    te=[r for r in test if r.words[0][:1]in ('p','t')and len(r.words[0])>=2]
    lbl=np.asarray([r.words[0][0]=='p'for r in te],int)
    bins=defaultdict(list)
    for i,r in enumerate(te):bins[r.groups[0],min(2,(len(r.words[0])-2)//2)].append(i)
    X=np.asarray([[int(replace_initial(r.words,x)[0]in prev)for x in ['p','t','k','']]for r in te],float)
    rng=np.random.default_rng(151227);N=20000;M=np.broadcast_to(lbl,(N,len(te))).copy()
    for js in bins.values():M[:,js]=rng.permuted(M[:,js],axis=1)
    diff=lambda m:m@X/lbl.sum()-(1-m)@X/(1-lbl).sum()
    observed=diff(lbl);sims=np.max(np.abs(diff(M)),axis=1)
    outs['specificity']=dict(order=['p','t','k','delete'],p_minus_t=observed.tolist(),B=N,
                        p=(1+int((sims>=max(abs(observed))-1.e-12).sum()))/(N+1),
                        bins={' '.join(map(str,k)):[len(j),int(lbl[j].sum())]for k,j in bins.items()})
    return outs
def score(D,V):
    inn=json.loads(gzip.decompress((HOME/'measurements.json.gz').read_bytes()))
    a,_,_=vms(V);fit,test,s=assign(a['Q20'],'Q20');fit=[x for x in fit if len(x.words)>=15];test=[x for x in test if len(x.words)>=15]
    g,matched=geometry(inn['rows'],fit,test)
    inc=major(*[[replace_initial(r.words,'')for r in matched[k]]for k in ('fit','test')])
    inc['testable']=all(inc['first'][k]>=20 for k in ('fit_n','test_n'))
    out=dict(controls=controls(D),physical=g,separable_recovery=inc,lexical=lex_transform(fit,test))
    write(HOME/'results.json',out)
    for label in ['fit','test']:
        print(label,'known p',g[label]['p_initials'],'missing',len(g[label]['p_coverage_missing']))
        for k,typ in g[label]['details'].items():
            r=typ['raw'];print(k,r['n'],r.get('clear'),r.get('joint'),'band',typ['band_raw']['n'],typ['band_raw'].get('clear'),'dark/light',typ['dark'].get('clear'),typ['light'].get('clear'))
    print('recovery',inc)
    for letter in ('p','t'):
        print(letter,out['lexical'][letter]['train_choice'],[(k,x['test_interior_hits'],x['test_n'])for k,x in out['lexical'][letter]['results'].items()])
    print('specificity',out['lexical']['specificity']['p'])
if __name__=='__main__':score(Path(sys.argv[1]),Path(sys.argv[1])/'ZL3b-n.txt')

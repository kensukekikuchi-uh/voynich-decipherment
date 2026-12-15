"""Exhaustive 28-year Julian Sunday-letter identity masks vs physically indexed ring.
Reuse the actual constraints, not angle-based zodiac alignment or candidate readings.
Only Python standard library for lexical audit. NumPy optional in image audit."""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
import random,hashlib,json,re,subprocess,sys
BASE=Path(__file__).resolve().parent
SOURCES={
'ZL3b-n.txt':('https://www.voynich.nu/data/ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
'IT2a-n.txt':('https://www.voynich.nu/data/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
'RF1b-e.txt':('https://www.voynich.nu/data/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
'RF1b-er.txt':('https://www.voynich.nu/data/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
'GC2a-n.txt':('https://www.voynich.nu/data/GC2a-n.txt','b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f'),
'ms438-p52.jpg':('https://iiif.wellcomecollection.org/image/b19672676_ms_438_0012.JP2/full/1050,/0/default.jpg','e4606a8dd8ce87d9cd0d9cce2c06ee01d5427a477d43297b7a70ce58514bc9f9'),
'ms438-p53.jpg':('https://iiif.wellcomecollection.org/image/b19672676_ms_438_0013.JP2/full/1050,/0/default.jpg','772115e55713e4278b9b41e6e079524374e311d0aa74b3b08ae631cfbe354936'),
'geo103r.jpg':('https://digi.ub.uni-heidelberg.de/diglitData/image/cpg832/4/103r.jpg','a843aa4b28cdc3e6df3416d9ec8830d90d8777261e01473279ea377d8c0040b1'),
'oresme.jpg':('https://commons.wikimedia.org/wiki/Special:FilePath/Oresme%20Spheres%20%28detail%29.jpg?width=650','3bc6f7a3d74f60acc2e26f7c832b6e284e94bf73b77f90ca914c42cd63ba3760'),
'57crop.jpg':('https://collections.library.yale.edu/iiif/2/1006187/650,165,2100,2550/1850,/0/default.jpg','69073530ff46dfee2924d6baa0e148c6ee61750b36ae7c5f2894825e0cbb7e5f'),
'57m.jpg':('https://collections.library.yale.edu/iiif/2/1006187/full/800,/0/default.jpg','025121b5fd761ab4397eeee794a39c8d477420aed01136d6e4495071b15dcf72'),
'67r2crop.jpg':('https://collections.library.yale.edu/iiif/2/1006194/2535,150,2230,2460/1200,/0/default.jpg','c5b79d1ba7fc5397031954db38ac50c4e32efb287135f532ca72917f859955f2')
}
def inputfile(name,fetch=False):
    p=next((d/name for d in [BASE/'inputs',BASE,BASE.parent,BASE.parent/'calendar'] if (d/name).is_file()),BASE/'inputs'/name)
    if fetch and not p.is_file():
        raw=subprocess.check_output(['curl','-fsSL','--max-time','90',SOURCES[name][0]])
        if hashlib.sha256(raw).hexdigest()!=SOURCES[name][1]:raise ValueError('Remote hash differs: '+name)
        p.parent.mkdir(exist_ok=True)
        with p.open('xb') as f:f.write(raw)
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCES[name][1]:raise ValueError('Local hash differs: '+name)
    return raw
def save(name,out):
    (BASE/name).write_text(json.dumps(out,indent=2,ensure_ascii=True,sort_keys=True)+'\n',encoding='utf-8')
BLACK=tuple('gedcbgfedbagfdcbafedcagfecba')
RED=tuple('facegbd')
ALPHABET='abcdefg'
def jan1(year):
    # Julian day number, noon integer convention. JDN %7 = Monday=0.
    y=year+4799;m=10
    return (1+(153*m+2)//5+365*y+y//4-32083)%7
def outer(year):return ALPHABET[(6-jan1(year))%7]
def inner(year):return ALPHABET[(5-jan1(year))%7] if year%4==0 else None
MODEL=tuple(outer(y) for y in range(1420,1448))
PHASES=[(a,b,MODEL[b:]+MODEL[:b] if a==1 else tuple(MODEL[(b-i)%28] for i in range(28))) for a in (1,-1) for b in range(28)]
def words(name=',',split=True,alt=0,uncertainty='first'):
    loci={}
    for row in inputfile(name).decode('latin-1').splitlines():
        m=re.match(r'^<(f[^.>]+)\.(\d+),(.)(..)>\s*(.*)',row)
        if not m:continue
        f,n,lead,kind,x=m.groups()
        if f not in ('f57v','f67r2'):continue
        raw=re.sub(r'<[^>]*>','',x.replace('<->','.').replace('<~>','?'))
        w=re.sub(r'\[([^\]]*)\]',lambda m:'?' if uncertainty=='mask' else m[1].split(':')[alt],raw)
        w=re.sub(r'[{}!\s]','',w)
        units=tuple(z for z in re.split(r'[.,]' if split else r'[.]',w if split else w.replace(',','')) if z)
        assert int(n) not in loci.setdefault(f,{})
        loci[f][int(n)]={'tokens':units,'kind':kind,'lead':lead}
    return loci
def known(w):return bool(w) and '?' not in w and w!='BLANK'
@lru_cache(None)
def template(o):
    d=defaultdict(list)
    for i,k in enumerate(o):d[k].append(i)
    return tuple(tuple(s) for s in d.values())
def fit(observed,expected):
    # Homophony is permitted in encoding: distinct script marks may decode to
    # the same day-letter. 'strict' asks also for identical visible labels when
    # the calendar expects the same letter. Neither rescues opposite requirements.
    classes=template(expected);nmatch=0;npairs=0;ecost=0;dcost=0;distinct=[];grouped=defaultdict(Counter)
    for g in classes:
        cnt=Counter(observed[i] for i in g if known(observed[i]))
        n=sum(cnt.values())
        if cnt:ecost+=n-max(cnt.values());distinct.append(len(cnt))
        npairs+=n*(n-1)//2;nmatch+=sum(k*(k-1)//2 for k in cnt.values())
        for g1,k in cnt.items():grouped[g1][expected[g[0]]]+=k
    for a in grouped.values():dcost+=sum(a.values())-max(a.values())
    return (ecost,dcost,nmatch,npairs)
def summary(x,y):
    out=fit(x,y)
    return dict(encode_edits=out[0],decode_edits=out[1],matching_pairs=out[2],covered_pairs=out[3],
                strict_identity=out[0]==out[1]==0,known=sum(known(w) for w in x))
def ring_fit(x):
    L=len(x);arr=[];n_strict=0;n_decode_only=0;n_encode_only=0
    for i in range(L):
        v=tuple(x[(i+j)%L] for j in range(28))
        for sign,phase,o in PHASES:
            e,d,a,b=fit(v,o)
            n_strict+=int(e==d==0);n_decode_only+=int(d==0);n_encode_only+=int(e==0)
            arr.append((e,d,a,b,i,sign,phase))
    winners={}
    scores={'encode':lambda v:v[0],'decode':lambda v:v[1],
            'joint':lambda v:v[0]+v[1],
            'equality_rate':lambda v:-v[2]/v[3] if v[3] else 0}
    for name,f in scores.items():
        b=min(arr,key=f);same=[a for a in arr if f(a)==f(b)]
        winners[name]=dict(placement=[b[4]+1,b[5],b[6]],fit_details=b[:4],n_ties=len(same),
                error_or_negative_match_fraction=round(f(b),8))
    without=next(o for sign,phase,o in PHASES if sign==1 and phase==0)
    literal28=None if L!=28 else summary(x,without)
    return dict(n_calls=len(arr),fixed_order_if_native28=literal28,n_strict=n_strict,
                n_decode_only=n_decode_only,n_encode_only=n_encode_only,best=winners)
def comp(x,lag,circular=False):
    # Never line up a later missing unit by shifting it in favor of recurrence.
    vals=[(x[i],x[(i+lag)%len(x)]) for i in range(len(x) if circular else max(0,len(x)-lag))
          if known(x[i]) and known(x[(i+lag)%len(x)])]
    return [sum(a==b for a,b in vals),len(vals)]
def repeat(x):
    L=len(x)
    def block_score(i):
        a=x[:17];b=x[i*17:(i+1)*17]
        c=[(u,v) for u,v in zip(a,b) if known(u) and known(v)]
        return [sum(u==v for u,v in c),len(c)]
    return dict(n=L,known=sum(known(w) for w in x),types=len(set(w for w in x if known(w))),
        lag17_no_wrap=comp(x,17),lag17_with_wrap=comp(x,17,True),other_lags={j:comp(x,j) for j in [4,7,14,19,28]},
        block0_vs_later_blind=[block_score(i) for i in [1,2,3]],last_cycle_vs_previous=summary(x[51:68],x[34:34+len(x[51:68])]) if L>=68 else None)
def randomize_v(x,n=4096):
    rng=random.Random(20261215)
    target=comp(x,17)[0];a=list(x);keys=Counter()
    for _ in range(n):
        rng.shuffle(a)
        keys[comp(a,17)[0]]+=1
    return dict(real=target,n=n,mean=round(sum(k*v/n for k,v in keys.items()),8),
                at_least_as_high=sum(v for k,v in keys.items() if k>=target),max=max(keys))
def controls():
    assert BLACK==MODEL and RED==tuple(inner(y) for y in range(1420,1448) if y%4==0)
    assert jan1(2000)==4  # Julian Jan 1 was Gregorian Jan 14, a Friday.
    assert jan1(1583)==1  # Julian Jan 1 was Gregorian Jan 11, a Tuesday.
    assert jan1(1420)==0 and outer(1420)=='g' and inner(1420)=='f'
    assert tuple(outer(y) for y in range(1392,1420))==BLACK
    assert tuple(outer(y) for y in range(1424,1452))!=BLACK
    rng=random.Random(5214229);repeat_res=[]
    ref=tuple(chr(0xe011+ord(v)-97) for v in BLACK) # predetermined positive surrogate
    # Mask many arbitrary cells, but ask if a strict match is informative: unknowns
    # alone can create a match in several phases, so print coverage and ambiguity.
    for masked in [0,3,7,14,21]:
        res=[]
        for d in range(100):
            slots=set(rng.sample(range(28),masked))
            obs=tuple('?' if i in slots else w for i,w in enumerate(ref))
            checks=[fit(obs,o) for a,b,o in PHASES]
            ok=[t for t in checks if t[:2]==(0,0)]
            res.append((len(ok),ok[0][3]))
        repeat_res.append(dict(masked=masked,n=100,any=sum(c>0 for c,p in res),unique_per_direction_phase=sum(c==1 for c,p in res),
             distinct_phases_min_max=[min(x[0] for x in res),max(x[0] for x in res)],pair_count_min_max=[min(x[1] for x in res),max(x[1] for x in res)]))
    fake=tuple(str(j) for j in range(19))
    extended=fake+fake[:9]
    # The unique, nonweekly gold values cannot produce a same-value pair. Do
    # not pretend this extended 28-window is historically a competing tool.
    return dict(wellcome_black=''.join(BLACK),wellcome_inner=''.join(RED),
         julian_start_equivalent=1420,
         historical_fixed_order=summary(BLACK,MODEL),planted_bijective=summary(ref,MODEL),
         positive_allow_missing=repeat_res,model_28_letter_counts=Counter(MODEL),
         nine_extra_gold_slots_fake=summary(extended,MODEL),
         visual_non_year_comparators={'Wellcome MS.438 p.53 unique Golden Number labels':19, 'Heidelberg Cpg 832 f.103r green planetary captions':7, 'BnF fr.565 f.69r planet-name bands':7},
         strength_notes='28 annual values and seven leap markings are required by this specific format; 19-cell gold diagram is different.')
def run():
    cases={}
    for file,reading,split in product([n for n in SOURCES if n.endswith('.txt')],['first','last','masked'],[True,False]):
        if reading!='first' and file!='ZL3b-n.txt':continue
        k=file+'/'+reading+('/split' if split else '/join')
        w=words(file,split=split,alt=-1 if reading=='last' else 0,uncertainty='mask' if reading=='masked' else 'first')
        x=w['f57v'][3]['tokens'];a=ring_fit(x);b=repeat(x)
        redfields=tuple(n for n,x0 in w.get('f67r2',{}).items() if n<=12 and x0['kind']=='L0')
        cases[k]=dict(whole_second_ring_repeat=b,stress_test_allow_all_window_placements=a,
            red_f67r2_loci=redfields,red_f67r2_lengths=[len(w['f67r2'][n]['tokens']) for n in redfields])
        if k in ['ZL3b-n.txt/first/split','IT2a-n.txt/first/split','RF1b-e.txt/first/split']:
            cases[k]['repeat_permutation_reference']=randomize_v(x)
        if split: print(k,b['n'],b['known'],b['types'],b['lag17_no_wrap'],b['block0_vs_later_blind'],
                    a['n_calls'],a['n_strict'],a['n_decode_only'],a['n_encode_only'],a['best'])
    save('format.json',dict(controls=controls(),voynich=cases,
         evidence='Most broadly, at least one same-symbol/different-weekday contradiction defeats any deterministic decode. Different-symbol/same-weekday alone defeats a one-to-one equivalent notation, not a homophonic code.',
         caution='All 28-site target windows fictitious possibilities, no physically marked period; conditional pairs are not independent.'))
if __name__=='__main__':
    if '--manifest' in sys.argv:
        for k,(u,h) in SOURCES.items():print(h,u)
    elif '--fetch' in sys.argv:
        for k in SOURCES:
            if k.endswith('.txt') or '--scans' in sys.argv:inputfile(k,True);print('OK',k)
    else:run()

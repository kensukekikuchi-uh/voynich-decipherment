"""Held repeat prediction and radial transfer on precommitted indices.
Vocabulary strings are input transcriptions, never asserted meanings."""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import combinations,product
from math import atan2,degrees,hypot
import hashlib,json,re,random,subprocess,sys
BASE=Path(__file__).resolve().parent
SOURCES={
 'ZL3b-n.txt':('https://www.voynich.nu/data/ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT2a-n.txt':('https://www.voynich.nu/data/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'RF1b-e.txt':('https://www.voynich.nu/data/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
 'RF1b-er.txt':('https://www.voynich.nu/data/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
 'GC2a-n.txt':('https://www.voynich.nu/data/GC2a-n.txt','b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f'),
 'f57v.json':('https://simoneresearch.com/research/voynich/explorer/data/v1/folio/f57v.json','a5c45d27a322ce90603eaecc829aa764eb0d52f54ac59bdd82c7e4f3e1bfdee3'),
 'f67v1.json':('https://simoneresearch.com/research/voynich/explorer/data/v1/folio/f67v1.json','b3dfb5d1187388009db84cd39ce6c8e3107cba4d2cde073b6028719a442f42b3'),
 '57crop.jpg':('https://collections.library.yale.edu/iiif/2/1006187/650,165,2100,2550/1850,/0/default.jpg','69073530ff46dfee2924d6baa0e148c6ee61750b36ae7c5f2894825e0cbb7e5f'),
 '1006195-full.jpg':('https://collections.library.yale.edu/iiif/2/1006195/full/full/0/default.jpg','4799e8ebd8d968ea28dae919cfb86065566662b4e77c8b429d12e3e6e685638b')
}
def read_file(key,fetch=False):
    p=next((d/key for d in [BASE/'inputs',BASE.parent,BASE.parent/'calendar'] if (d/key).is_file()),BASE/'inputs'/key)
    url,h=SOURCES[key]
    if fetch and not p.is_file():
        raw=subprocess.check_output(['curl','-fsSL','--max-time','120','--retry','2',url])
        assert hashlib.sha256(raw).hexdigest()==h,key
        p.parent.mkdir(exist_ok=True)
        with p.open('xb') as f:f.write(raw)
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=h:raise ValueError(key)
    return raw
def read(k,alt=0,split=True):
    f=defaultdict(dict)
    for row in read_file(k).decode('latin-1').splitlines():
        m=re.match(r'^<(f57v|f67v1)\.(\d+),(.)(..)>\s*(.*)',row)
        if not m:continue
        fol,n,lead,group,text=m.groups()
        x=re.sub(r'<[^>]*>','',text.replace('<->','.').replace('<~>','?'))
        x=re.sub(r'\[([^]]*)\]',lambda v:v[1].split(':')[alt],x)
        x=re.sub(r'\{([^}]+)\}',r'\1',x)
        def canon(z):
            return ''.join(z.split())
        out=[canon(v) for v in re.split(r'[.,]' if split else r'[.]',x if split else x.replace(',','')) if canon(v)]
        f[fol][int(n)]=dict(words=out,group=group)
    return f
def att(x):return bool(x) and '?' not in x
def literal(a,b):
    s=[i+1 for i,(x,y) in enumerate(zip(a,b)) if att(x) and att(y)]
    z=[i for i in s if a[i-1]==b[i-1]]
    return z,s
def majority(t):
    op=[]
    for j in range(17):
        c=Counter(a[j] for a in t if att(a[j]))
        w=c.most_common(1)
        op.append(w[0][0] if w and w[0][1]>=2 else '?')
    return tuple(op)
def groups(train):
    rows=[set(x for x in col if att(x)) for col in zip(*train)]
    graph=defaultdict(set)
    co={v:{i for i,c in enumerate(rows) if v in c} for v in set.union(*rows)}
    for row in rows:
        if len(row)<2:continue
        for x,y in combinations(sorted(row),2):
            if len(co[x])==len(co[y])==1:graph[x].add(y);graph[y].add(x)
    out={};comp=[]
    for v in sorted(graph):
        if v in out:continue
        a={v};stack=[v]
        while stack:
            for s in graph[stack.pop()]-a:a.add(s);stack.append(s)
        key='~'.join(sorted(a));comp.append((sorted(a),next(iter(co[v]))+1))
        for p in a:out[p]=key
    return out,comp
SHIFTS=[(s,k,tuple((i*s+k)%17 for i in range(17))) for s,k in product((1,-1),range(17))]
def glyph(w,mode):
    # Preserve extended IVTFF @NNN; marks as single units, and do not
    # mistake the h of a bench for its own endpoint.
    g=re.findall(r'@\d+;|ckh|cfh|cph|cth|ch|sh|.',w)
    if not g: return '?'
    return g[0] if mode=='head' else g[-1]
def level(ref,seq):
    s=[(x,y) for x,y in zip(ref,seq) if att(x) and att(y)]
    m=len(s)
    exact=sum(x==y for x,y in s)
    expected_eq=0;observed_eq=0;both_eq=0
    for (x,y),(z,w) in combinations(s,2):
        expected_eq+=int(x==z);observed_eq+=int(y==w);both_eq+=int(x==z and y==w)
    # One-to-one consistency by maximum weight bipartite matching, standard
    # small integer DP over the target's recurring signs (which are few).
    ref_types=sorted(set(x for x,y in s))
    obs_types=sorted(set(y for x,y in s))
    if len(obs_types)>12 or len(ref_types)>12:
        from scipy.optimize import linear_sum_assignment
        c=Counter(s)
        w=[[c[x,y] for y in obs_types] for x in ref_types]
        I,J=linear_sum_assignment(w,maximize=True)
        edit=sum(w[i][j] for i,j in zip(I,J))
    else:
        c=Counter(s)
        dp={0:0}
        for x in ref_types:
            nxt=dict(dp)
            for j,y in enumerate(obs_types):
                w=c[x,y]
                if w==0:continue
                for mask,z in dp.items():
                    if not (1<<j)&mask:
                        e=mask|(1<<j);nxt[e]=max(nxt.get(e,0),z+w)
            dp=nxt
        edit=max(dp.values())
    return exact,m,expected_eq,observed_eq,both_eq,edit,len(ref_types),len(obs_types)
def samepair(ref,x,selected_idx):
    # Pair graph score from recurring units only. Fine for 0/1 edges;
    # the 'both distinct' majority does not count as matching.
    rr=[ref[i] for i in selected_idx];ss=[x[i] for i in selected_idx]
    val=d=er=et=0
    for i,j in combinations(range(len(rr)),2):
        if not all(att(u) for u in [rr[i],rr[j],ss[i],ss[j]]):continue
        k=(rr[i]==rr[j]);m=(ss[i]==ss[j])
        er+=k;et+=m;val+=k and m;d+=1
    return val,er,et,d
def simplemax(ref,seq,perms):
    m=[]
    for s,k,q in perms:
        vals=[(ref[i],seq[j]) for i,j in enumerate(q) if att(ref[i]) and att(seq[j])]
        exact=sum(x==y for x,y in vals)
        r=samepair(ref,[seq[j] for j in q],range(17))[0]
        m.append((exact,r))
    return m
def alignment(ref,x,perms=SHIFTS,runs=4999):
    # Fixed two scores. For random calibration, entire 17-position alignment
    # maximum is recomputed, including shape-equivalence orientation search.
    test=[[x[i] for i in q] for s,k,q in perms]
    allscores=[level(ref,seq) for seq in test]
    names=['literal','co_compared','repeat_pairs_expected','repeat_pairs_target','repeat_pairs_both',
           'one_to_one_compatible_max','reference_types','target_types']
    main=dict(zip(names,allscores[0]))
    best=max(s[0] for s in allscores);best_pair=max(s[4] for s in allscores)
    ge={'literal':sum(s[0]>=main['literal'] for s in allscores),
        'repeat':sum(s[4]>=main['repeat_pairs_both'] for s in allscores)}
    rng=random.Random(1717261215)
    # Key precomputation keeps null scoring comparable and tractable.
    r_pairs=[(i,j) for i,j in combinations(range(17),2) if att(ref[i]) and ref[i]==ref[j]]
    null=Counter()
    for _ in range(runs):
        a=list(x);rng.shuffle(a)
        eq=0;rp=0
        for d,s,q in perms:
            eq=max(eq,sum(ref[i]==a[j] and att(ref[i]) for i,j in enumerate(q)))
            rp=max(rp,sum(a[q[i]]==a[q[j]] and att(a[q[i]]) for i,j in r_pairs))
        null['max_literal_ge']+=eq>=best
        null['max_repeat_ge']+=rp>=best_pair
    return dict(geometric=main,ge_geometric=ge,
                all_max=dict(literal=best,repeat=best_pair,one_to_one=max(s[5] for s in allscores)),
                nominal_first11_held6=refval(ref,x),
                d17=[dict(sign=s,shift=k,**dict(zip(names,v))) for (s,k,q),v in zip(perms,allscores)],
                shuffle_n=runs,shuffle_ge_adjusted=dict(null))
def refval(ref,x):
    # Fit keys only on previous angular 11 indexed loci; do not adjudicate new
    # symbols by their own labels. Conflicting reference keys are left unknown.
    cmap=defaultdict(set)
    for a,b in zip(ref[:11],x[:11]):
        if att(a) and att(b):cmap[a].add(b)
    test=[]
    for i,(a,b) in enumerate(zip(ref[11:],x[11:]),12):
        expected=cmap.get(a,set())
        if att(b) and len(expected)==1:
            test.append((i,next(iter(expected))==b))
    return dict(n_predictable=len(test),results=test)
def rotate_compare(a,b):
    if len(b)!=17:return None
    p=[len(literal(a,[b[j] for j in q])[0]) for s,k,q in SHIFTS]
    return dict(n_ge=sum(v>=p[0] for v in p),fixed=p[0],max=max(p))
def census_57():
    raw=json.loads(read_file('f57v.json'))
    by=[w for w in raw['words'] if w[1]==2]
    scale=1850/2100
    x0=960/scale+650;y0=1132/scale+165
    held=[]
    for i in range(51,len(by)):
        bb=by[i][2]
        if bb:
            x=(bb[0]+bb[2])/2-x0;y=(bb[1]+bb[3])/2-y0
            theta=round(degrees(atan2(x/.984,-y))%360,3)
            held.append(dict(slot=i-50,angle=theta,box=bb))
    return dict(indexed_slots=len(by),boxed_slots=sum(w[2] is not None for w in by),
        held_boxed_centers=held,
        scope='Used after frozen pixel scoring only. Positional boxes are sparse and are not new transcription.')
def census_geometry():
    t=json.loads(read_file('f67v1.json'))
    C=json.loads((BASE/'radial-plan.json').read_text())['sun_center_at_original_px'];obs=[]
    for i in range(12,29):
        allw=sorted([v for v in t['words'] if v[1]==i],key=lambda z:int(z[0].split('.w')[-1]))
        arr=[]
        for j,v in enumerate(allw,1):
            if not v[2]:continue
            lx,ty,rx,by=v[2];x=(lx+rx)/2-C[0];y=(ty+by)/2-C[1]
            arr.append((j,round(hypot(x,y)),round(degrees(atan2(x,-y))%360,2)))
        # Strong outward verification requires >=2 located words and a compact ray.
        span=max((v[2] for v in arr),default=0)-min((v[2] for v in arr),default=0)
        verified=len(arr)>=2 and span<10 and all(a[1]<b[1] for a,b in zip(arr,arr[1:]))
        obs.append(dict(locus=f'f67v1.{i+1}',radial_words=arr,verify_outward=verified,
                        suspected_misbox=len(arr)>=2 and span>=10))
    return obs
def run():
    versions={};ratings={}
    for ver,alt,split in product([x for x in SOURCES if x.endswith('.txt')],[0,-1],[True,False]):
        if alt and ver!='ZL3b-n.txt':continue
        a=read(ver,alt,split)
        v=a['f57v'][3]['words']
        kind=ver+'/'+('first' if alt==0 else 'last')+('/split' if split else '/join')
        if len(v)<51:continue
        train=[tuple(v[i*17:(i+1)*17]) for i in range(3)]
        h=tuple(v[51:])
        majority_1=majority(train);emap,merged=groups(train)
        f=lambda y:tuple(emap.get(x,x) for x in y)
        m2=majority([f(t) for t in train]);bounds=None
        if len(h)==17:
            bounds=dict(primary='exact_v1',literal=literal(majority_1,h),equivalent=literal(m2,f(h)),
                        alignment_null=rotate_compare(majority_1,h),observed=False)
        elif h and h[0]=='oe' and len(h)==16 and ver=='GC2a-n.txt':
            # Two physical slots seen in independently counted target band,
            # Allen position corroboration using two explicit boxes. Post hoc
            # segmentation harmonization, not changing diplomatic file.
            z=('o','e')+h[1:]
            bounds=dict(primary='GC_post_score_physical_oe_split',literal=literal(majority_1,z),equivalent=literal(m2,f(z)),
                        alignment_null=rotate_compare(majority_1,z),observed=True)
        elif len(h)==18 and ver=='IT2a-n.txt':
            z=h[:17]
            bounds=dict(primary='IT_prefix_without_diplomatic_terminal_extra',literal=literal(majority_1,z),
                        equivalent=literal(m2,f(z)),alignment_null=rotate_compare(majority_1,z),observed=True)
        ex=[dict(position=i+1,train=list(z),majority=majority_1[i],
                 held=h[i] if i<len(h) else None) for i,z in enumerate(zip(*train))]
        versions[kind]=dict(n_loci=len(v),literal_prediction=bounds,
                 alternatives_in_first_three=[i+1 for i,z in enumerate(zip(*train)) if len(set(w for w in z if att(w)))>1],
                 learned_equivalence=merged,unresolved_from_training=[i+1 for i,x in enumerate(majority_1) if not att(x)],
                 training_pairwise_agreement=[tuple(map(len,literal(train[i],train[j]))) for i,j in combinations(range(3),2)],
                 one_position_profile=ex if ver=='ZL3b-n.txt' and alt==0 and split else None)
        if ver not in ('ZL3b-n.txt','RF1b-e.txt','IT2a-n.txt') or alt or not split:continue
        rays=[a['f67v1'][i]['words'] for i in range(13,30)]
        q={'first_unit':[glyph(w[0],'head') for w in rays],
           'last_word_head':[glyph(w[-1],'head') for w in rays],
           'last_word_tail':[glyph(w[-1],'tail') for w in rays],
           'first_word':[w[0] for w in rays],
           'last_word':[w[-1] for w in rays]}
        ratings[ver]={m:alignment(majority_1,x) for m,x in q.items()}
        print(kind,'held',bounds and (len(bounds['literal'][0]),len(bounds['literal'][1])),
              'actual radial', {m:(r['geometric']['literal'],r['geometric']['co_compared'],r['geometric']['repeat_pairs_both'],
                                   r['geometric']['repeat_pairs_expected'],r['geometric']['repeat_pairs_target'],r['all_max']) for m,r in ratings[ver].items()},flush=True)
    obs=census_geometry()
    print('Observed outward in',sum(q['verify_outward'] for q in obs),'of 17 rays (coordinates are sparse); possible boxing error in',sum(q['suspected_misbox'] for q in obs))
    (BASE/'transfer.json').write_text(json.dumps(dict(edition_and_segmentation=versions,
       outward_geometry_obs=obs, f57v_held_auxiliary_boxes=census_57(),
       radial_transfer=ratings,
       warning='Source transcript field, not grade based on semantic readings; no flexible segment splitting. Derived geometry: Ryan Allen glyph-map (CC BY 4.0) via Simone Systems Research. Late source fields held no trust as decoding.'),indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    if '--manifest' in sys.argv:
        for k,(u,h) in SOURCES.items():print(h,u)
    elif '--fetch' in sys.argv:
        for k in SOURCES:
            if not k.endswith('.jpg') or '--images' in sys.argv:read_file(k,True);print('OK',k)
    else:run()

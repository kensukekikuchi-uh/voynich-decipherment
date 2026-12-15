#!/usr/bin/env python3
"""Independently count fixed, figure-associated IVTFF labels. No lexical decoding."""
from collections import Counter
from csv import DictReader
from hashlib import sha256
from pathlib import Path
import json,re,sys

F=('f72v1','f72v2','f73r','f73v')
S=('word','initial2','final2')
L=re.compile(r'^<(f7[23][rv]\d*)\.(\d+),.[Ll][sz]>')
A=('ckh','cth','cph','cfh','ch','sh')
DY='d.y'
SHA={
 'ZL':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'geometry':'a2d96e544c17b828337e998b04cc42c754d24a69adedaec017885725b281c18c',
 'f72v1':'9001f4de05160f80705a549d99ec2dbc695ea14eca6cda36ae65da76de64ac00',
 'f72v2':'c9953c118b375f8268293685393356972fde11e47c63fc9195f47ea850d1c0f8',
 'f73r':'094c5eb2e98d32e5184b7a826ab692e03d5d0028d84729838ec4d363db553af1',
 'f73v':'12651beb0645d889c7404dc6b70488cc877af45364e9077932fe09380a93ca55',
}
# Cases in the cited 2026-09-27 census: transcribed figure labels without a star, or an unclear patch.
NO_STAR={('f72v2',24),('f73v',19)}
NOT_SEEN={('f73v',18)}

def check(path,key):
    if sha256(path.read_bytes()).hexdigest()!=SHA[key]: raise ValueError(path)

def word_shapes(w):
    w=re.sub(r'<(![^>]*|[%$])>','',w).translate(str.maketrans('','','{}')).strip('.').lower()
    if not re.fullmatch(r'[a-z]+',w):return {}
    a=[]; i=0
    while i<len(w):
        x=next((s for s in A if w.startswith(s,i)),w[i]); a.append(x); i+=len(x)
    ans={}
    if len(w)>=4:ans['word']=w
    if len(a)>=3: ans.update(initial2='.'.join(a[:2]),final2='.'.join(a[-2:]))
    return ans

def get_raw(path):
    out={}
    for l in path.read_text(encoding='latin-1').splitlines():
        m=L.match(l)
        if m and m[1] in F:
            k=(m[1],int(m[2])); assert k not in out
            out[k]=word_shapes(l[m.end():].strip())
    return out

def coh(d,fams,f,plus,excepts,unclear):
    in_f={k:v for k,v in d.items() if k[0]==f and k not in excepts}
    out={}
    for fam in fams:
        out[fam]={}
        for c in ('census_or_strict_positive','census_complement','strict_geometry_unknown'):
            keys=sorted(n for n in in_f if (('strict_geometry_unknown' if n in unclear else
                  ('census_or_strict_positive' if n in plus else 'census_complement'))==c))
            eligible=[n for n in keys if fam in in_f[n]]
            cts=Counter(in_f[n][fam] for n in eligible)
            out[fam][c]={'total':len(keys),'eligible':len(eligible),'counts':dict(sorted(cts.items())),
                         'ending_d_y_loci':[n[1] for n in eligible if fam=='final2' and in_f[n][fam]==DY]}
    return out

def summarize(by,faces):
    result={}
    for fam in S:
        pos=[by[f][fam]['census_or_strict_positive']['counts'] for f in faces]
        ns=[by[f][fam]['census_complement']['counts'] for f in faces]
        pp=sorted(set.intersection(*(set(v) for v in pos)))
        nc=[by[f][fam]['census_complement']['eligible'] for f in faces]
        pc=[by[f][fam]['census_or_strict_positive']['eligible'] for f in faces]
        def entry(w):return {'feature':w,'positives':[c.get(w,0) for c in pos], 'complement':[c.get(w,0) for c in ns]}
        may_register=[y for y in pp if min(nc)>=10 and sum(c[y] for c in pos)>=3 and sum(c.get(y,0) for c in ns)<=1]
        result[fam]={'eligible_positive':pc,'eligible_complement':nc,
                     'seen_in_every_positive_panel':[entry(w) for w in pp],
                     'qualifying_training_features':may_register if faces==F[:2] else None}
    return result

def d_y_bound(by):
    out={}
    for name,fs in [('discovery',F[:2]),('separate_leaf',F[2:])]:
        out[name]={}
        for g in ('census_or_strict_positive','census_complement'):
            tk=[by[f]['final2'][g] for f in fs]
            a=sum(t['total'] for t in tk); b=sum(t['eligible'] for t in tk); c=sum(t['counts'].get(DY,0) for t in tk)
            out[name][g]={'observed':[c,b],'possible_full_numerator_bounds':[c,c+a-b],'full_n':a}
    return out

def main():
    G,Z,I,P=map(Path,sys.argv[1:5]); check(G,'geometry');check(Z,'ZL');check(I,'IT')
    geom={(row['folio'],int(row['locus_id'])):row for row in DictReader(G.open(),delimiter='\t')}
    crown=set(geom); strict={k for k,r in geom.items() if r['strict_angular']=='yes'}
    assert len(crown)==17 and strict=={('f72v1',8)}
    A,B=get_raw(Z),get_raw(I); assert set(A)==set(B) and len(A)==120
    paired={k:{fam:A[k][fam] for fam in S if fam in A[k] and fam in B[k] and A[k][fam]==B[k][fam]} for k in sorted(A)}
    boxes={}; off_image=set(); links={}
    for f in F:
        p=P/(f+'.json');check(p,f); d=json.loads(p.read_bytes());
        labels={int(o[0].split('.')[-1]):o[3] for o in d['lines'] if o[1]=='L'}
        assert set(labels)=={k[1] for k in paired if k[0]==f}
        boxes[f]={'labels':len(labels),'with_box':sum(v is not None for v in labels.values()),'off_image_lines':d['off_image_lines']}
        off_image.update((f,n) for n,b in labels.items() if b is None)
        for k,o in geom.items():
            if k[0]!=f:continue
            assert labels[k[1]]==[int(x) for x in o['atlas_box_xyxy'].split(',')]
        lk={int(x[0].split('.')[1]):x[1:] for x in d['label_links'] if x[0].startswith(f+'.')}
        links[f]={n:lk[n] for ff,n in sorted(crown) if f==ff}
    D={}
    cases=[('original_census',crown,set(),set()),('strict_angular',strict,set(),crown-strict),
           ('without_two_known_starless',crown,NO_STAR,set()),
           ('without_known_starless_one_unseen_star_one_unboxed_label',crown,NO_STAR|NOT_SEEN|off_image,set())]
    for name,c,omit,geo_u in cases:
        by={f:coh(paired,S,f,c,omit,geo_u) for f in F}
        public_by_face={f:{fam:{c:{key:x for key,x in tally.items() if key!='counts'}
                              for c,tally in allc.items()} for fam,allc in rows.items()}
                        for f,rows in by.items()}
        d={'omitted':[list(k) for k in sorted(omit)],'by_face':public_by_face,
           'discovery':summarize(by,F[:2]),'held_descriptive':summarize(by,F[2:]),
           'four_panels_descriptive':summarize(by,F), 'd_y_and_missing_bounds':d_y_bound(by)}
        d['fixed_predictions']=sum(len(v['qualifying_training_features']) for v in d['discovery'].values());
        assert d['fixed_predictions']==0
        d['confirmatory_trials']=0
        D[name]=d
    extra=NO_STAR|NOT_SEEN|off_image
    o={'atlas_geometry':boxes,'atlas_candidate_links':links,
       'sensitivity_cases_not_new_preregistrations':D,
       'conservative_exclusions_feature_agreement':{f'{k[0]}.{k[1]}':paired[k] for k in sorted(extra)}}
    print(json.dumps(o,indent=1,ensure_ascii=False))
if __name__=='__main__':main()

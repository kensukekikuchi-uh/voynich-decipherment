#!/usr/bin/env python3
import argparse, collections,csv,hashlib,json,re,itertools
from pathlib import Path

D=Path(__file__).parent
TRAIN=('f72v1','f72v2'); HELD=('f73r','f73v')
SHAZ='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
SHAI='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'
FAMS=('word','initial2','final2')
SEG=re.compile('ckh|cth|cph|cfh|ch|sh|[a-z]')
LINE=re.compile(r'^<(f\d+[rv]\d*)\.(\d+),.L[zs]>\s*(.*?)\s*$',re.M)

def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
def jj(x):return json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n'
def vbits(s):
    a=re.sub(r'<![^>]*>|<[%$]>','',s).replace('{','').replace('}','').strip('.').lower()
    if not re.fullmatch('[a-z]+',a): return {}
    gr=SEG.findall(a); out={}
    if len(a)>=4:out['word']=a
    if len(gr)>=3:
        out['initial2']='.'.join(gr[:2]);out['final2']='.'.join(gr[-2:])
    return out

def src(path,folios):
    lines={}
    for m in LINE.finditer(Path(path).read_text('latin1')):
        f,n,raw=m.groups()
        if f not in folios:continue
        key=(f,int(n));assert key not in lines;lines[key]=vbits(raw)
    return lines

def data(folios):
    assert set(folios)<=set(TRAIN+HELD)
    z=src(args.zl,folios);i=src(args.it,folios)
    return {k:{f:z[k][f]for f in FAMS if f in z[k] and f in i[k] and z[k][f]==i[k][f]}for k in sorted(z.keys()&i.keys())}, {f:[sum(k[0]==f for k in z),sum(k[0]==f for k in i)]for f in folios}

def select(f,mode):
    fol,n=f
    if (fol,n) not in heads:return False
    if mode=='census': return True
    if heads[fol,n]=='yes':return True
    return None

def summary(d,mode,fols):
    result={}
    for fm in FAMS:
        rows={}
        for f in fols:
            pos=collections.Counter();neg=collections.Counter(); unknown=0; excluded=0
            for k,v in d.items():
                if k[0]!=f:continue
                cls=select(k,mode)
                if cls is None: unknown+=1;continue
                if fm not in v: excluded+=1; continue
                if cls:pos[v[fm]]+=1
                else:neg[v[fm]]+=1
            rows[f]={'pos':pos,'neg':neg,'geometry_unknown':unknown,'no_agreement_for_feature':excluded}
        result[fm]=rows
    return result

def shared_key_stats(rows,fam):
    q=rows[fam];fols=list(q)
    feats=set.union(*(set(q[f]['pos'])for f in fols))
    def info(k):
        return {'feature':k,'pos':[q[f]['pos'][k]for f in fols],'neg':[q[f]['neg'][k]for f in fols]}
    items=[info(k)for k in sorted(feats)]
    def sorting(el):return (-sum(el['pos']),sum(el['neg']),el['feature'])
    return sorted(items,key=sorting)

def totals(rows):
    return {fam:{f:{'eligible_crowns':sum(t['pos'].values()),'eligible_census_negatives':sum(t['neg'].values()),'geometry_unknown':t['geometry_unknown'],'no_feature_agreement':t['no_agreement_for_feature']}for f,t in r.items()}for fam,r in rows.items()}

def section(folios,phase):
    d,counts=data(folios);o={'paired_Ls_or_Lz_locus_total':len(d),'locus_counts_zl_it':counts,'folio_order':folios,'modes':{}}
    for mode in ('strict','census'):
        rows=summary(d,mode,folios);T=totals(rows)
        M={'totals':T,'modes_description':'angulated visual subset' if mode=='strict' else 'original broad published census kept fixed','features':{}}
        for fam in FAMS:
            items=shared_key_stats(rows,fam);all_pages=[x for x in items if all(x['pos'])]
            e={'any_crown_feature_max':items[0]if items else None,'any_across_pages':all_pages[0]if all_pages else None,
               'top_two_noncrown':{f:[list(p) for p in sorted(rows[fam][f]['neg'].items(),key=lambda q:(-q[1],q[0]))[:2]]for f in folios}}
            if phase=='train':
                enough_neg=all(x['eligible_census_negatives']>=10 for x in T[fam].values())
                matches=[x for x in items if sum(x['pos'])>=3 and all(x['pos']) and sum(x['neg'])<=1 and enough_neg]
                e['fixed_feature']=matches[0]if matches else None
                # Always report the shape of the closest losing candidate, but never register it.
                near=[x for x in all_pages if sum(x['pos'])>=3]
                e['repeated_across_both_training_faces_before_negative_filter']=near
                e['trained']=bool(matches)
            else:
                t=training['modes'][mode]['features'][fam]['fixed_feature']
                e['test_of_registered_feature']=None
                if t is not None:
                    f=t['feature'];q=rows[fam]
                    apos=[q[v]['pos'][f]for v in folios];aneg=[q[v]['neg'][f]for v in folios]
                    en=[T[fam][v]['eligible_census_negatives']for v in folios]
                    enough_pos=sum(x['eligible_crowns']for x in T[fam].values())>=4 and all(x['eligible_crowns']>0 for x in T[fam].values())
                    if enough_pos and min(en)>=10:
                        e['test_of_registered_feature']={
                            'tested':True,'feature':f,'pos':apos,'neg':aneg,
                            'pass':sum(apos)>=4 and all(apos) and sum(aneg)<=.10*sum(en)}
                    else:e['test_of_registered_feature']={'tested':False,'blocker':'too-few-visible-eligible-loci'}
            M['features'][fam]=e
        o['modes'][mode]=M
    return o

p=argparse.ArgumentParser();p.add_argument('phase',choices=['train','held','summary']);p.add_argument('zl');p.add_argument('it');args=p.parse_args()
assert sha(args.zl)==SHAZ and sha(args.it)==SHAI
assert sha(D/'PLAN.md')==(D/'PLAN-LOCK').read_text().split()[0]
assert sha(D/'geometry.tsv')==(D/'GEOMETRY-LOCK').read_text().split()[0]
with (D/'geometry.tsv').open() as f:
    heads={(r['folio'],int(r['locus_id'])):r['strict_angular']for r in csv.DictReader(f,delimiter='\t')}
assert len(heads)==17
if args.phase=='train':print(jj(section(TRAIN,'train')),end='')
else:
    training=json.loads((D/'training.json').read_text())
    assert sha(D/'training.json')==(D/'TRAINING-LOCK').read_text().split()[0]
    assert jj(training)==jj(section(TRAIN,'train'))
    h=section(HELD,'held')
    if args.phase=='held':print(jj(h),end='')
    else:
        d,_=data(TRAIN+HELD);M=summary(d,'census',TRAIN+HELD)
        z={f:[r for r in shared_key_stats(M,f) if all(r['pos'])][:4] for f in FAMS}
        print(jj({'fixed_train_cand_n':{x:sum(bool(training['modes'][x]['features'][f]['fixed_feature'])for f in FAMS)for x in ('strict','census')},'registered_confirmatory_transfer_trials':{x:sum(bool(h['modes'][x]['features'][f]['test_of_registered_feature'])for f in FAMS)for x in ('strict','census')},'descriptive_feature_present_among_crowns_of_all_four_panels':z}),end='')

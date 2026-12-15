"""Post-outcome diagnostics; they do not replace the locked endpoints."""
from audit import (AUX, PRED, FIRST, INPUTS, PLATES, YALE, Path, C, it, Fraction, argparse, math,
                   verify, parse_mss, read_mss, tei, records, dump)
EXTRA={
    'f77v.jpg':(YALE+'1006213/full/full/0/default.jpg','e2e2f629753bfe6a9c111d8157ac63cfc4524966cbf367ddaaffece07cffdab2'),
    'f81v.jpg':(YALE+'1006221/full/full/0/default.jpg','bb1a2316e7fc2966f5761f591d79339c75dcfbc6c2c9ab2b88a37e800266d4bf'),
    'f103r.jpg':(YALE+'1006254/full/full/0/default.jpg','28a65644ebf9a16dc41c073e6535117d924765fae6af474dbd1e3fe2b167beda'),
    'f105r.jpg':(YALE+'1006258/full/full/0/default.jpg','0401750e6d83ed74cd4fea79f99c2aba5e2c8dcd90ed0f2641be81c7b722e82f')
}
# JPEG, upper-left origin, [left, top, right, bottom), no sharpening.
CROPS={'f3r.jpg':[(345,495,1418,1360),(348,1576,1890,1940),(335,1940,2264,2560),(950,1980,1660,2250)],
       'f77v.jpg':[(1430,1950,2210,2160)], 'f81v.jpg':[(820,455,1680,650)],
       'f103r.jpg':[(1680,180,2590,580)], 'f105r.jpg':[(390,1640,1620,1930)]}
def plates(data,fetch,dest):
    verify(data,PLATES|EXTRA,fetch)
    if dest is not None:
        from PIL import Image
        dest.mkdir(parents=True,exist_ok=True)
        for filename,boxes in CROPS.items():
            with Image.open(data/filename) as im:
                for i,box in enumerate(boxes):
                    im.crop(box).save(dest/(filename[:-4]+'-'+str(i+1)+'.png'))
def adjacency(rows):
    """Exact null for THESE rows: each row with both in fact has one of each kind."""
    pairs=[];p0=Fraction(1);directed=Fraction(1)
    for _,loc,w in rows:
        if 'dal' not in w or 'saiin' not in w:continue
        assert w.count('dal')==w.count('saiin')==1
        a=w.index('saiin')+1;b=w.index('dal')+1;n=len(w)
        pairs.append([loc,n,a,b])
        # Uniformly permute tokens within the same uninterrupted part of a line.
        # n*(n-1) ordered position pairs, n-1 pairs in each adjacent direction.
        p0*=Fraction(n-2,n);directed*=Fraction(n-1,n)
    return {'line_length_saiinRank_dalRank':pairs,
            'hits':sum(abs(a-b)==1 for _,_,a,b in pairs),
            'p_at_least_one_either_order':float(1-p0),
            'p_at_least_one_saiin_before_dal':float(1-directed)}
def line_attenuation(pos,layouts):
    """Additional forced line cuts within sentences. Mean over all circular offsets,
    never permitting new adjacencies. Not an estimate of actual historical layouts."""
    cnt=C.Counter(map(len,(w for _,_,w in layouts)));total=sum(k*v for k,v in cnt.items())
    assert total>0
    denom=C.Counter();mass=C.Counter()
    for _,_,form,hints in pos:
        denom[form]+=1
        ds=[h[0] for h in hints]
        if ds:
            mass[form]+=sum(freq*sum(any(0<=i+d<size for d in ds) for i in range(size))
                            for size,freq in cnt.items())
    return {k:round(mass[k]/total,5) for k in sorted(denom)}
def history(data,msrows):
    reg=list(it.chain.from_iterable(item[1] for item in tei(data)))
    keys={g:{AUX[w] for _,_,words in rows for w in words if w in AUX} for g,rows in msrows.items()}
    test_keys={'all':set(AUX.values()),'visible_IT_main':keys['main'],'visible_IT_other':keys['other'],
               'remove_je':set(AUX.values())-{'je'},'je_only':{'je'},'sam_only':{'sam'}}
    out={}
    for k,forms in test_keys.items():
        info,pos=records(reg,forms,{'dal':'dal','dam':'dam'},3);info.pop('strata')
        info['additional_cuts_IT_main_expected_hits']=line_attenuation(pos,msrows['main'])
        out[k]=info
    return out
def minim(rows):
    out={}
    for name,forms,labels in [('dain',set(AUX),PRED|{'dain':'dam'}),
                              ('short_i_family',set(AUX)|{'sain','sein','shoin'},PRED|{'dain':'dam'}),
                              ('short_i_first',FIRST|{'sain','sein','shoin'},PRED|{'dain':'dam'})]:
        info,pos=records(rows,forms,labels,1 if name=='short_i_first' else 3)
        info.pop('strata');out[name]=info
    return out
def run(data):
    out={}
    for code in ['IT2a','VT0e','ZL3b']:
        allrows=list(parse_mss(data,code));buckets={g:list(read_mss(allrows,g)) for g in ('main','other')}
        if code=='IT2a':
            out['power_controls']=history(data,buckets)
        out[code]={g:{'adjacency_sam_dal':adjacency(rows),'minim':minim(rows)} for g,rows in buckets.items()}
    return out
def checks():
    ex=[('p','r',['saiin','dal','x','x'])]
    assert adjacency(ex)['p_at_least_one_either_order']==.5
    assert adjacency(ex)['p_at_least_one_saiin_before_dal']==.25
    assert adjacency(ex+ex)['p_at_least_one_either_order']==.75
    pos=[('r',1,'dal',[(1,'x')]),('r',1,'dam',[(-2,'x'),(2,'x')])]
    assert line_attenuation(pos,ex)=={'dal':.75,'dam':1}
    assert line_attenuation(pos,[('p','r',['x'])])=={'dal':0,'dam':0}
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('data',type=Path)
    ap.add_argument('--download',action='store_true');ap.add_argument('--plates',action='store_true')
    ap.add_argument('--crop-to',type=Path);ap.add_argument('--output',type=Path,default=Path('.'))
    args=ap.parse_args()
    checks();verify(args.data,INPUTS,args.download)
    if args.plates or args.crop_to:plates(args.data,args.download,args.crop_to)
    args.output.mkdir(parents=True,exist_ok=True)
    result=run(args.data);dump(args.output/'sensitivity.json',result)
    for k,v in result['power_controls'].items():
        print(k,v['dal'],v['dam'],v['p_plus'],v['additional_cuts_IT_main_expected_hits'])
    for group,item in result['IT2a'].items():
        print(group,item['adjacency_sam_dal'])
        print(group,[(k,v['dal'],v['dam']) for k,v in item['minim'].items()])

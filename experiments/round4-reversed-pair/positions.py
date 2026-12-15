"""Locate narrow regions of the original checksummed Yale photographs. No images redistributed.
Usage: python -B positions.py "$D" "$VM_INK" "$VM_CONTROLS/f68r1.js" [external_scratch]
NumPy; optional Pillow for private crop verification only.
"""
from pathlib import Path
import sys,io,csv,zipfile,hashlib,json,collections,re
import numpy as np
from pair import HERE,check,write,rows,IVTFF
M='d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e'
VT='a817e7fbfac800e3728fe2cafc3375e16bfb0bb444ed9648414ff9b897a79edf'
NAMES=['f67r','f68r','f75v','f76v','f81v','f101v-part','f101v+f102r-part','f103v','f106r','f108r','f111r','f111v']
MANUAL={'f101v.23.w3':('f101v-part',[843,2440,1288,2630]),
        'f101v.27.w18':('f101v+f102r-part',[2075,2850,2610,3060]),
        'f81v.3.w2':('f81v',[998,468,1512,672]),
        'f81v.8.w4':('f81v',[1400,745,2012,967])}
def spelling(a):return a['reading'].replace(' ','').replace('+','')
def frame(a):return [int(a['ink_'+k])for k in ['x0','y0','x1','y1']]
def star(rows,boxes):
    labels,B=json.load(check(boxes,VT).open())
    A=collections.defaultdict(list);V=collections.defaultdict(list)
    for r in rows.values():
        if r['page']!='f68r1'or r['image']!='f68r':continue
        x,y,w,h=frame(r)
        A[spelling(r)].append([(x+w)/2,(y+h)/2])
    for i,x,y,w,h in B:V[labels[i][0]].append([x+w/2,y+h/2,1.])
    W=sorted(k for k in A if k!='ockhy'and len(A[k])==len(V[k])==1 and re.fullmatch('[a-z]+',k))
    X=np.array([V[k][0]for k in W]);Y=np.array([A[k][0]for k in W])
    fit=np.ones(len(X),bool)
    for _ in range(8):
        T=np.linalg.lstsq(X[fit],Y[fit],rcond=None)[0]
        err=np.linalg.norm(X@T-Y,axis=1)
        new=err<=max(18,3*np.median(err))
        if np.array_equal(new,fit):break
        fit=new
    assert len(V['ockhy'])==1 and len(X)>=20
    pos=np.round(V['ockhy']@T).astype(int)[0].tolist()
    return dict(checked='f68r1.21',input_sha256=VT,anchors_n=len(X),retained=int(sum(fit)),
        anchor_y_center_range=[float(min(X[:,1])),float(max(X[:,1]))],target_xy=V['ockhy'][0][:2],
        extrapolation=True,median_error_px=round(float(np.median(err)),2),p90_error_px=round(float(np.percentile(err,90)),2),
        estimated_center_px=pos,affine=np.round(T,6).tolist(),crop=[640,1450,1260,1920])
def main(D,S,B,out=None):
    with zipfile.ZipFile(check(S/'glyph.zip',M))as z:
        def tab(a):return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+a+'.tsv')),delimiter='\t')
        src={r['image']:r for r in tab('pages')if r['image'] in NAMES}
        W={r['word_id']:r for r in tab('words')if r['image']in NAMES and r['ink_x0']}
    for k,d in src.items():
        check(S/'raw'/(k+'.jpg'),d['sha256'])
    st=star(W,B)
    data=check(D/'ZL3b-n.txt',IVTFF['ZL3b-n.txt']).read_text('latin1').splitlines()
    L={(p,n):w for p,n,t,w in rows(data)}
    R=json.loads((HERE/'results.json').read_text())
    def box(p,n,i,a,b):
        tag=p+'.'+str(n)+'.w';loc=tag+str(i)
        assert L[p,n][i-1:i+1]==(a,b)
        ns=[W.get(tag+str(j))for j in (i,i+1)]
        if loc in MANUAL:
            assert sum(r is None for r in ns)==1
            k,crop=MANUAL[loc]
            source='one mask plus adjacent manual window'
        else:
            assert all(ns)and ns[0]['image']==ns[1]['image']
            k=ns[0]['image'];u,v=map(frame,ns)
            crop=[min(u[0],v[0])-48,min(u[1],v[1])-52,max(u[2],v[2])+48,max(u[3],v[3])+52]
            source='two word masks'
        assert all(not w or (w['image']==k and spelling(w)==f)for w,f in zip(ns,(a,b)))
        return dict(first=loc,forms=[a,b],image=k,crop=crop,basis=source,
            mask_trust=[r['trust']if r else None for r in ns],ink_xyxy=[frame(r)if r else None for r in ns])
    pairs=[]
    def emit(item):
        n=item['n'];i=item['field'];p=item['p'];v=item['v'];x=item['x'];dn=item['v_donor_lines']
        assert len(dn)==1;d=dn[0];z=L[p,d]
        j,=[j+1 for j,(a,b)in enumerate(zip(z,z[1:]))if (a,b)==(x,v)]
        a=box(p,d,j,x,v);b=box(p,n,i,'q'+v,x)
        agreed=any(t['p']==p and t['v']==v and t['x']==x and n==t['q_row']and d in t['v_rows']for t in R['common_anchors'])
        pairs.append(dict(three_editions_same_lines=agreed,donor=a,reverse=b))
    for h in R['other_quires']['ZL3b-n.txt']['hits']:emit(h)
    seed=[box('f67r2',42,2,'chos','ockhy'),box('f67r2',74,5,'qockhy','chos')]
    seed[0].update(crop=[2960,1910,3640,2450],rotate_ccw=201)
    seed[1].update(crop=[3200,2750,4090,3040])
    write(HERE/'positions.json',dict(sources=src,map_sha256=M,star=st,seed=seed,comparisons=pairs))
    print('Original images',len(src),'seed',st,'comparison occurrences',len(pairs),'paired rows',sum(q['three_editions_same_lines']for q in pairs))
    if out:
        from PIL import Image
        out=out.resolve();assert not out.is_relative_to(HERE);out.mkdir(parents=True,exist_ok=True)
        chunks=[q[w]for q in pairs for w in ['donor','reverse']]+seed+[dict(first='f68r1.21',image='f68r',crop=st['crop'])]
        for k in NAMES:
            with Image.open(S/'raw'/(k+'.jpg')) as img:
                for q in chunks:
                    if q['image']!=k:continue
                    c=img.crop(tuple(q['crop']))
                    if 'rotate_ccw'in q:c=c.rotate(q['rotate_ccw'],expand=True)
                    c.save(out/(q['first']+'.png'))
if __name__=='__main__':main(*map(Path,sys.argv[1:]))

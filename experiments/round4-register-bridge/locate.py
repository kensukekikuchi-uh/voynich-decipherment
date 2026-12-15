"""Optional geometric reproduction; no JPEG or source coordinate file is distributed.
Usage: python -B locate.py /dir/full-resolution-f82v.jpg /dir/glyph.zip /dir/f82v.js
Only reads pinned source data. No script from those files is executed.
"""
from pathlib import Path
import io,sys,zipfile,json,csv,collections,hashlib,re
import numpy as np
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main(img,archive,vt):
    files=[img,archive,vt]
    fingerprints=[digest(p)for p in files]
    assert fingerprints==['4c86853e2d6e62690ec0106dcc3812c95f009022b06e7edfd347386728003142',
                         'd0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e',
                         '1bf52aebf86915bf4fcff4213b2cde220dbcef4a97601a57395bc2d31d7ea612']
    with zipfile.ZipFile(archive)as z:
        def table(q):return csv.DictReader(io.TextIOWrapper(z.open('glyph-map/'+q+'.tsv')),delimiter='\t')
        src=next(a for a in table('pages')if a['image']=='f82v')
        assert src['sha256']==fingerprints[0]
        rows=[r for r in table('words')if r['image']==r['page']=='f82v'and r['ink_x0']]
    A=collections.defaultdict(list);B=collections.defaultdict(list)
    for r in rows:
        a=r['reading'].replace(' ','').replace('+','')
        A[a].append((r['locus'],[(int(r['ink_'+k+'0'])+int(r['ink_'+k+'1']))/2 for k in 'xy']))
    labels,boxes=json.load(vt.open())
    for ind,x,y,w,h in boxes:B[labels[ind][0]].append((x,y,w,h))
    # Independent of any word-by-word sequence alignment. Exclude both lines and
    # all ambiguous spelling anchors on either side, including the two target boxes.
    X=[];Y=[]
    for a,other in sorted(A.items()):
        if len(other)!=1 or len(B[a])!=1 or a=='olkol' or not re.fullmatch('[a-z]+',a):continue
        loc,y=other[0]
        if loc in ('f82v.37','f82v.46'):continue
        x0,y0,w,h=B[a][0]
        X.append((x0+w/2,y0+h/2,1.));Y.append(y)
    X,Y=np.array(X),np.array(Y)
    assert len(X)>=30
    # Robust affine fit for photo scale only; no biological assignment.
    use=np.ones(len(X),bool)
    for _ in range(8):
        T=np.linalg.lstsq(X[use],Y[use],rcond=None)[0]
        err=np.linalg.norm(X@T-Y,axis=1)
        active=err<=max(18,3*np.median(err))
        if np.all(use==active):break
        use=active
    assert np.percentile(err,90)<35
    out=dict(source=src['iiif_image'],size=[int(src['width']),int(src['height'])],
        sha256=fingerprints,unique_anchor_n=len(X),retained=int(sum(use)),
        median_error_px=round(float(np.median(err)),2),p90_error_px=round(float(np.percentile(err,90)),2),
        fitted=np.round(T,6).tolist(),evidence=[])
    # These values are y-sorted. They are not assumed to be in IVTFF file order.
    assert len(B['olkol'])==2
    centers=[]
    for (x,y,w,h),loc in zip(sorted(B['olkol'],key=lambda z:z[1]),['f82v.37','f82v.46']):
        C=np.array([(i,j,1)for i in (x,x+w)for j in(y,y+h)])@T
        l,t=np.floor(np.min(C,axis=0)).astype(int);r,b=np.ceil(np.max(C,axis=0)).astype(int)
        centers.append(C.mean(axis=0))
        out['evidence'].append(dict(checked_locus=loc,vt_box=[x,y,w,h],estimated_xyxy=list(map(int,(l,t,r,b)))))
    out['center_separation_px']=round(float(np.linalg.norm(centers[0]-centers[1])),2)
    assert out['evidence'][0]['estimated_xyxy'][3]<out['evidence'][1]['estimated_xyxy'][1]
    Path(__file__).with_name('geometry.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('unique anchors:',len(X),'p90',out['p90_error_px'],'centers',out['center_separation_px'],out['evidence'])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))

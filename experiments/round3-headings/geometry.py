"""Read Yale source pixels, track exact letter matches against Allen map, obtain full-height joint components.
For image and coordinate credits, see README.md and ../round2-units/prepare.py.
Do not load abbreviation prepare.py in the same process as this script.
"""
from pathlib import Path
import sys,os,math,json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round2-units'))
from ink import MAP, MAPSHA, DATA, parse, table, probe, digest, transfile, measure_line, aligned, read_allen, photographs, groups_mask
from PIL import Image
from scipy import ndimage
import numpy as np
import io,zipfile
from collections import Counter
TAGS=[f'f{n}{side}'for n in [*range(103,109),*range(111,117)]for side in 'rv' if not (n==116 and side=='v')]
CUTS={'raw':.44,'dark':.58,'light':.30}
MIN_GAP=.525
def measures(maskA,maskB,raw,h,extra=False):
    xa,ya=maskA;xb,yb=maskB
    if min(len(xa),len(xb))<8:return
    p=round(.35*h)
    x0=max(0,int(min(xa.min(),xb.min()))-p)
    x1=min(raw.shape[1],int(max(xa.max(),xb.max()))+p+1)
    y0=max(0,int(min(ya.min(),yb.min()))-p)
    y1=min(raw.shape[0],int(max(ya.max(),yb.max()))+p+1)
    if not (0<x1-x0<2000 and 0<y1-y0<1500):return
    if (min(ya.min(),yb.min())<y0 or max(ya.max(),yb.max())>=y1 or
        min(xa.min(),xb.min())<x0 or max(xa.max(),xb.max())>=x1):return
    a=raw[y0:y1,x0:x1].astype('float32')
    contrast=np.percentile(a,77)-a
    ref=max(38,float(np.percentile(contrast,98.8)))
    out={'extent_gap':round(float(xb.min()-xa.max()-1)/h,4),
         'first_extent_height':round(float(ya.max()-ya.min()+1)/h,4),
         'seed_sizes':[len(xa),len(xb)],'box':[x0,y0,x1,y1]}
    for mode,fac in CUTS.items():
        lab,n=ndimage.label(contrast>max(16,fac*ref),np.ones((3,3),dtype=np.uint8))
        hits=[];dens=[]
        for x,y in [maskA,maskB]:
            cc=np.bincount(lab[y-y0,x-x0],minlength=n+1)
            dens.append(round(float(1-cc[0]/len(x)),4))
            cc[0]=0
            hits.append(cc>=max(5,math.ceil(.10*len(x))))
        out[mode]=dict(shared=bool(np.any(hits[0]&hits[1])),ink_coverage=dens,valid=min(dens)>=.15)
        if extra:
            if not (np.any(hits[0]) and np.any(hits[1])):dist=None
            elif out[mode]['shared']:dist=0.
            else:
                dt=ndimage.distance_transform_edt(~hits[0][lab])
                dist=round(float(max(0.,dt[hits[1][lab]].min()-1.)/h),5)
            out[mode]['component_gap']=dist
    return out
def analyze(tag,imgsha,z,Z,I,meta,counts,extra=False):
    base=DATA/'raw'/(tag+'.jpg')
    assert digest(base)==imgsha
    raw=np.asarray(Image.open(base).convert('L'))
    with np.load(io.BytesIO(z.read('glyph-map/masks/'+tag+'.npz')),allow_pickle=False) as pack:
        m={k:pack[k]for k in pack.files}
    wids={w:i for i,w in enumerate(m['words'])}
    keep=(m['letter']>=0)&(m['images'][m['image']]==tag)
    wo=m['word'][keep];x=m['x'][keep];y=m['y'][keep];ll=m['letter'][keep]
    if np.any(wo[1:]<wo[:-1]):
        sort=np.argsort(wo,kind='stable')
        wo,x,y,ll=[a[sort]for a in (wo,x,y,ll)]
    start=np.searchsorted(wo,np.arange(len(wids)+1))
    def seed(w,j):
        i=wids[w];a=slice(start[i],start[i+1]);ind=ll[a]==j
        return x[a][ind],y[a][ind]
    rows=[]
    for loc,img,X,Y in groups_mask(m):
        if img!=tag or loc not in Z:continue
        L=Z[loc]
        if extra and loc=='f112v.42':
            assert L.words[0]=='?' and I[loc].words[0]=='poly'
            # Do not replace the rest of this line with IT; between-word controls require independently aligned ZL/IT.
        counts['P0_mapped_lines']+=1
        if len(L.words)<1:continue
        a=measure_line(X,Y,raw)
        if a is None:continue
        x0,h,dice,info=a
        it,_=aligned(L,I.get(loc))
        positions=[];off=0
        for j,word in enumerate(L.words):
            key=loc+'.w'+str(j+1);mark=meta.get(key)
            ok=(word!='?' and mark and mark[1]==word and mark[0]==tag and len(mark[-1])==len(word) and key in wids)
            positions.append((off,key,word,mark if ok else None));off+=len(word)
        def pair(wa,ja,wb,jb,kind):
            idx,k,u,z1=positions[wa];idx2,l,v,z2=positions[wb]
            if not z1 or not z2:return
            if len(u)<=ja or len(v)<=jb:return
            a,b=z1[-1][ja],z2[-1][jb]
            pos=idx+ja
            assert pos+1==idx2+jb
            if not(math.isfinite(a)and math.isfinite(b)):return
            ordered=.12*h<=b-a<=6*h
            if not ordered and not (extra and kind=='first'):return
            if kind=='inside' and (L.mark[pos]!=0 or it[pos]!=0):return
            if kind=='between' and (L.mark[pos]!=1 or it[pos]!=1):return
            ma=seed(k,ja);mb=seed(l,jb)
            d=measures(ma,mb,raw,h,extra=extra)
            if d is None:return
            d.update(loc=loc,kind=kind,left=wa+1,right=wb+1,chars=u[ja]+v[jb],
                     centers=[round(a,2),round(b,2)],h=round(h,3),dice=round(float(dice),4),trust=[z1[2],z2[2]],
                     zl=int(L.mark[pos]),it=int(it[pos]))
            yc=float(np.median(mb[1]))
            xs=[u[np.abs(v-yc)<=.5*h] for u,v in (ma,mb)]
            band=[float(np.median(v))if len(v)>=6 else -1000 for v in xs]
            validband=min(band)>0 and .12*h<=band[1]-band[0]<=6*h
            d['band_centers']=band if validband else None
            for mode in CUTS:
                if not ordered:
                    if validband:
                        z2=probe(info[mode],np.array(band)-x0,h)[0]
                        d[mode].update(bandgap=round(float(z2[0]),5),bandsep=bool(z2[0]>=MIN_GAP and not d[mode]['shared']))
                    continue
                z=probe(info[mode],np.array([a-x0,b-x0]),h)[0]
                d[mode].update(gap=round(float(z[0]),5),separated=bool(z[0]>=MIN_GAP and not d[mode]['shared']))
                if validband:
                    z2=probe(info[mode],np.array(band)-x0,h)[0]
                    d[mode].update(bandgap=round(float(z2[0]),5),bandsep=bool(z2[0]>=MIN_GAP and not d[mode]['shared']))
            return d
        if extra and loc=='f112v.42':
            primary=positions[0];key=primary[1];candidate=meta[key]
            assert candidate[1]=='poly' and candidate[0]==tag and len(candidate[-1])==4 and key in wids
            positions[0]=(0,key,'poly',candidate)
            r=pair(0,0,0,1,'first')
            if r:
                r.update(zl=-1,it=0,extra_note='First pair only: ZL ambiguous at second glyph; IT and trace agree')
                rows.append(r)
            positions[0]=primary
        elif len(positions[0][2])>1:
            r=pair(0,0,0,1,'first')
            if r:rows.append(r)
        elif len(positions)>1:
            r=pair(0,0,1,0,'first')
            if r:rows.append(r)
        # Fixed earliest eligible noninitial probe for each kind. Never choose by measured gap.
        for typ in ['inside','between']:
            for j in range(1,len(positions)-1):
                r=pair(j,0,j,1,'inside') if typ=='inside' else pair(j,len(positions[j][2])-1,j+1,0,'between')
                if r:
                    rows.append(r);break
    counts.update(r['kind']for r in rows)
    print(tag,'measured',len(rows),'in',raw.shape,flush=True)
    return rows
def main():
    extra='--clearance' in sys.argv
    photographs(TAGS)
    assert digest(MAP)==MAPSHA
    Z=parse(transfile('ZL3b-n.txt'));I=parse(transfile('IT2a-n.txt'))
    counts=Counter();data=[]
    with zipfile.ZipFile(MAP)as z:
        meta=read_allen(z)
        pages={r['image']:{k:r[k]for k in ['iiif_image','sha256']}for r in table(z,'pages')if r['image']in TAGS}
        for tag in TAGS:data.extend(analyze(tag,pages[tag]['sha256'],z,Z,I,meta,counts,extra))
    print(counts)
    obj=dict(mapsha=MAPSHA,pages=pages,counts=dict(counts),cut=MIN_GAP,rows=data)
    import gzip
    (HERE/('clearance.json.gz'if extra else 'measurements.json.gz')).write_bytes(gzip.compress(json.dumps(obj,separators=(',',':'),sort_keys=True).encode(),mtime=0))
if __name__=='__main__':main()

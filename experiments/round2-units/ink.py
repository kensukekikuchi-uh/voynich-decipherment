#!/usr/bin/env python3
"""Estimate physical cuts from line ink, with no EVA labels in measure_line().
The Allen map is used for line localization and relating already detected gaps to
candidate locations; masks never supply circle labels or word edges to the model.
All credit and licence details in README.md. Numerical data only, not a translation."""
from prepare import *
import collections as co, difflib, itertools, json, math, sys
from dataclasses import dataclass
import numpy as np
from scipy import ndimage
from PIL import Image
UNKNOWN=-1; JOIN=0; SPACE=1; UNCERTAIN=2; FIGURE=3
@dataclass
class Line:
    loc:str; hand:str; var:str; section:str; words:list; letters:str; mark:list; index:list
def parse(p):
    lines={}
    for s in p.read_text(encoding='latin1').splitlines():
        m=re.match(r'^<(f[^.>]+)>',s)
        if m:
            pg=m.group(1);props=dict(re.findall(r'\$(\w)=(.)',s));hand=props.get('H','?')
            continue
        m=re.search(r'<@H=(.)>',s)
        if m:hand=m[1]
        m=re.fullmatch(r'<(f[^.>]+\.\d+),.P0>\s*(.*)',s)
        if not m:continue
        loc,s=m.groups()
        t=s.replace('<->','|').replace('<~>','?')
        t=re.sub(r'<[^>]*>','',t)
        t=re.sub(r'\[([^\]:]*)(?::[^\]]*)?\]','?',t)
        t=re.sub(r'@[0-9]+;','?',t.replace('{','').replace('}','').replace("'",''))
        pieces=re.split(r'([|.])',t);words=[];index=[];mark=[]
        for i,item in enumerate(pieces[::2]):
            if i:mark.append(SPACE if pieces[i*2-1]=='.' else FIGURE)
            tok=item.replace(',','')
            if not tok or not re.fullmatch('[a-z,]+',item) or ',,' in item or item.startswith(',') or item.endswith(','):
                tok='?';internal=[]
            else:
                internal=[UNCERTAIN if item[j+1]==',' else JOIN for j,x in enumerate(item[:-1]) if x!=',']
            words.append(tok);mark.extend(internal);index.extend((i+1,j) for j in range(len(tok)))
        assert len(index)==len(mark)+1
        assert loc not in lines
        lines[loc]=Line(loc,hand,props.get('L','?'),props.get('I','?'),words,''.join(words),mark,index)
    return lines
def aligned(L,T):
    # Keep only a four-letter exact window including both sides of the cut,
    # except at the very extremes of a line. Track exact whole-line matches too.
    marks=np.full(len(L.mark),UNKNOWN,dtype='i1');full=False
    if T is None:return marks,full
    s,t=L.letters,T.letters
    full=('?' not in s and s==t)
    m=difflib.SequenceMatcher(a=s,b=t,autojunk=False)
    for a,b,n in m.get_matching_blocks():
        start=0 if a==b==0 else 1
        stop=n-1 if a+n==len(s) and b+n==len(t) else n-2
        for k in range(start,stop):
            if '?' not in s[max(0,a+k-1):a+k+3]:
                marks[a+k]=T.mark[b+k]
    return marks,full

def read_allen(g):
    words={}
    for w in table(g,'words'):
        if not w['letters'].isdigit():continue
        key=w['word_id']
        words[key]=[w['image'],w['reading'].replace(' ','').replace('+',''),w['trust'],w['held_out']=='yes',[]]
    for r in table(g,'letters'):
        word=words.get(r['word_id'])
        if word is None:continue
        j=int(r['letter'])-1
        if j!=len(word[-1]):continue
        word[-1].append(float(r['cx']) if int(r['pixels'] or 0)>0 and r['cx'] else math.nan)
    return words

def sweep(ink,h):
    # Each ink component contributes its horizontal span to a scan-line table.
    # Segmentation happens on the entire lane BEFORE looking at any EVA interval.
    lab,n=ndimage.label(ink,np.ones((3,3),dtype=bool))
    counts=np.bincount(lab.ravel());valid=counts>max(5,round(.014*h*h));valid[0]=False
    fg=valid[lab]
    reach=np.full(ink.shape[1],-1,dtype='i4')
    for k,q in enumerate(ndimage.find_objects(lab),start=1):
        if q and valid[k]:reach[q[1].start]=max(reach[q[1].start],q[1].stop-1)
    reach=np.maximum.accumulate(reach)
    cols=fg.sum(0)
    def gaps(mark):
        x=np.flatnonzero(np.diff(np.r_[False,mark,False].astype('int8')))
        return [(float((a+b-1)/2),int(b-a)) for a,b in x.reshape(-1,2) if a and b<len(cols)]
    return dict(reach=reach,gaps=gaps(cols==0),soft=gaps(cols<=max(1,int(.07*h))),cols=cols,fg=fg)
def measure_line(X,Y,raw,keep_fg=False):
    # Inputs: merged in-row ink mask with all character identities erased; optionally the raw scan.
    # Only the coarse baseline, page scale and left/right limits come from the aggregate trace.
    if len(X)<100:return None
    x0=int(X.min());x1=int(X.max())+1;w=x1-x0
    if w<30:return None
    x=X-x0
    # Robust local midline from 96-pixel windows, interpolated across blank regions.
    centers=[];ys=[]
    for i in range(0,w,48):
        v=Y[(x>=i-24)&(x<i+72)]
        if len(v)>50:centers.append(i+24);ys.append(np.median(v))
    if len(centers)<1:return None
    y0=np.rint(np.interp(np.arange(w),centers,ndimage.median_filter(ys,3,mode='nearest'))).astype('int32')
    yy=Y-y0[x]
    lo,hi=np.percentile(yy,[25,75])
    h=float(np.clip(1.5*(hi-lo),14,38));t=int(np.ceil(1.05*h))
    sel=(yy>=-t)&(yy<=t);ink=np.zeros((2*t+1,w),dtype=bool);ink[yy[sel]+t,x[sel]]=True
    out={'mask':sweep(ink,h)}
    if raw is not None:
        # Measure darkness on the ORIGINAL Yale photograph. No letter shape, template or
        # label is read. Background estimate varies along the page to handle shading.
        y=y0[None,:]+np.arange(-t,t+1)[:,None];xi=np.arange(x0,x1)
        a=raw[y.clip(0,raw.shape[0]-1),xi.clip(0,raw.shape[1]-1)].astype('float32')
        bg=ndimage.maximum_filter1d(np.percentile(a,77,axis=0),max(3,int(.7*h)))
        bg=ndimage.gaussian_filter1d(bg,.4*h)
        contrast=bg[None,:]-a
        ref=max(38,float(np.percentile(contrast,98.8)))
        for key,cut in [('raw',.44),('dark',.58),('light',.30)]:
            out[key]=sweep(contrast>max(16,ref*cut),h)
        a,b=out['mask']['fg'],out['raw']['fg']
        dice=2*np.count_nonzero(a&b)/max(1,a.sum()+b.sum())
    else:dice=-1.
    for entry in out.values():
        # Width and location of each gap. No per-interval slicing or simulated blanks.
        for field in ('gaps','soft'):
            v=np.asarray(entry[field],dtype='float64').reshape(-1,2)
            entry[field]=(v[:,0],v[:,1])
        if not keep_fg:del entry['fg']
    return x0,h,dice,out
def probe(out,centers,h):
    a,b=centers[:-1],centers[1:];d=b-a
    def widths(field):
        x,w=out[field]
        start=x.searchsorted(a,side='left');end=x.searchsorted(b,side='left')
        result=np.zeros(len(a),dtype=float)
        if len(x):
            for j in np.flatnonzero(start<end):result[j]=w[start[j]:end[j]].max()/h
        return result
    def span(z):
        aa=np.rint(a+z*d).astype(int).clip(0,len(out['reach'])-1)
        bb=np.rint(b-z*d).astype(int)
        return (out['reach'][aa]>=bb).astype(int)
    return np.column_stack([widths('gaps'),widths('soft'),span(0.),span(.18)])
def anchors(L,meta,img,stats):
    centers=[];trust=[];held=[]
    for j,w in enumerate(L.words):
        wt=meta.get(f"{L.loc}.w{j+1}")
        if w!='?' and wt and wt[0]==img and w==wt[1] and len(wt[-1])==len(w):
            centers.extend(wt[-1]);trust.extend([int(wt[2].startswith('owner'))]*len(w))
            held.extend([int(wt[3])]*len(w));stats['aligned_words']+=1
        else:
            centers.extend([np.nan]*len(w));trust.extend([0]*len(w));held.extend([0]*len(w))
            stats['unaligned_words']+=1
    return np.array(centers),np.array(trust),np.array(held)
def groups_mask(m):
    # -1 denotes stray pixels (often entire lines above/below). No identities are kept.
    ids=m['word'];x=m['x'];y=m['y'];img=m['image'];words=m['words'];imgs=m['images']
    keep=m['letter']>=0
    ids=ids[keep];x=x[keep];y=y[keep];img=img[keep]
    labels=[w.rsplit('.',1)[0] for w in words]
    n={w:i for i,w in enumerate(dict.fromkeys(labels))}
    codes=np.array([n[w] for w in labels])[ids]
    ordidx=np.argsort(codes,kind='stable')
    idx=np.searchsorted(codes[ordidx],np.arange(len(n)+1))
    for loc,i in n.items():
        rows=ordidx[idx[i]:idx[i+1]]
        if len(rows)<50:continue
        tag=img[rows]
        if tag.min()!=tag.max():continue
        yield loc,str(imgs[tag[0]]),x[rows],y[rows]
def process(pages=None,raw_only=False):
    setup()
    Z,I,R=[parse(transfile(k)) for k in FILES]
    z=zipfile.ZipFile(MAP)
    meta=read_allen(z)
    seen=co.Counter()
    out=[];blind=[]
    names=[n for n in z.namelist() if n.startswith('glyph-map/masks/') and n.endswith('.npz')]
    new={n for n in pages} if pages else None
    raw_use=set(SHEETS)
    for step,n in enumerate(names):
        pg=Path(n).stem
        if (new and pg not in new) or (raw_only and pg not in raw_use):continue
        imfile=DATA/'raw'/(pg+'.jpg');raw=None
        if pg in raw_use:
            if not imfile.exists():raise FileNotFoundError(imfile)
            raw=np.asarray(Image.open(imfile).convert('L'))
        fol=int(re.match(r'f(\d+)',pg)[1]) if re.match(r'f(\d+)',pg) else None
        if not fol:continue
        with np.load(io.BytesIO(z.read(n)),allow_pickle=False) as m:
            for loc,img,X,Y in groups_mask(m):
                if loc not in Z:continue
                L=Z[loc];seen['rows']+=1
                if len(L.mark)<1:continue
                ans=measure_line(X,Y,raw if img==pg else None)
                if ans is None:continue
                x0,h,dice,g=ans
                centers,trust,held=anchors(L,meta,img,seen)
                centers-=x0;d=centers[1:]-centers[:-1]
                valid=np.isfinite(d)&(d>=max(2,h*.12))&(d<=h*6.0)
                valid&=np.array([m!=FIGURE for m in L.mark])
                seen['candidate']+=len(d);seen['usable']+=int(valid.sum())
                if not valid.any():continue
                itm,whole=aligned(L,I.get(loc));rfm,rfwhole=aligned(L,R.get(loc))
                safe=np.nan_to_num(centers,nan=-1000)
                scores={k:probe(v,safe,h) for k,v in g.items()}
                # False positives counted even when a gap rather than an anchor defines a cut.
                # All emitted cuts stay in the evaluation; insertions include duplicate candidates.
                if raw is not None and whole and valid.all() and set(itm)<={SPACE,JOIN} and len(d)>2:
                    x,w=g['raw']['gaps'];ijs=np.searchsorted(centers,x,side='right')-1
                    blind.append((loc,fol,int(sum(itm)),len(d),[(
                        round(float(b/h),5),int(k),int(0<=k<len(itm) and itm[k]==SPACE))
                        for b,k in zip(w,ijs)]))
                for i in np.flatnonzero(valid):
                    a,j=L.index[i];q=L.index[i+1][0]
                    word=L.words[a-1];own=int(trust[i] and trust[i+1])
                    tup=(fol,pg,int(loc.split('.')[1]),a,j,L.hand,L.var,L.section,
                         int(L.mark[i]),int(itm[i]),int(rfm[i]),int(whole),int(rfwhole),own,int(held[i] and held[i+1]),
                         L.letters[i:i+2],word[:3],len(word),round(h,3),round(float(dice),4),
                         round(float(d[i]/h),4),int(round(centers[i]+x0)),int(round(centers[i+1]+x0)))
                    for variant in ('mask','raw','dark','light'):
                        tup+=tuple(scores[variant][i]) if variant in scores else (-1.,)*4
                    out.append(tup)
        if step%25==0 or raw is not None:print(pg,step,len(out),len(blind),flush=True)
    dtype=[('folio','i2'),('page','U8'),('no','i2'),('word','i2'),('j','i2'),
           ('hand','U1'),('var','U1'),('sect','U1'),('zl','i1'),('it','i1'),('rf','i1'),
           ('whole','i1'),('rfwhole','i1'),('owner','i1'),('held','i1'),('pair','U2'),
           ('pre','U3'),('length','i2'),('h','f4'),('dice','f4'),('d','f4'),('xc','i4'),('xd','i4')]
    for variant in ('mask','raw','dark','light'):
        dtype.extend((variant+'_'+field,'f4' if j<2 else 'i1') for j,field in enumerate(('gap','weak','bridge','span')))
    a=np.array(out,dtype=dtype)
    print('Summary',seen,flush=True)
    return a,blind,dict(seen)
def save(data,blind,counts,file):
    np.savez_compressed(file,points=data,blind=json.dumps(blind,ensure_ascii=False),counts=json.dumps(counts))
def load(file):
    with np.load(file,allow_pickle=False) as a:
        return a['points'],json.loads(a['blind'].item()),json.loads(a['counts'].item())
if __name__=='__main__':
    pgs=sys.argv[1:]
    photos=[p for p in pgs if p in SHEETS] if pgs else SHEETS
    photographs(photos)
    a,blind,counts=process(pgs)
    save(a,blind,counts,(DATA/'pilot.npz') if pgs else HERE/'ink_features.npz')


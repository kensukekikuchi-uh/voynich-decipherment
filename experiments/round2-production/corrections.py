#!/usr/bin/env python3
"""Locate Zandbergen's existing public correction candidates in Yale RGB pages.
This is an image registration experiment, not detection of corrections or text.
No source images or facsimiles are redistributed. See SUPPLEMENT.md."""
from layout import *
from prepare import MAP,table,fetch
from scipy import signal,ndimage as nd
import numpy as np,zipfile,json
from PIL import Image
REFERENCE='https://voynich.nu/writing.html#nocorr'
MANIFEST="""8f1e22b82d88a317254667001b56aaf94ddf72356521b8e8259d22b771388431  f102v2_corr.jpg
0838ad40f73889cdc94da27a1740195f318a6f1c1bde6e3bf0ac1829a47a0eb1  f112r_corr.jpg
a41fbe964f3a166fcff6ea3f1d193b87a87e6307ad3b524462e913a5e024eecb  f16r_corr.jpg
2867d9c8a38a060e6a72226c0b86122d4bceb63648254da2ab607e9ec7eb25ef  f20v_corr.jpg
aa097d501f7c5cf5c43a59c2ff5a578e7ba2ac40d23996118cce3c371c9e8b07  f24v_corr.jpg
9d80bd8326ff54273f3cf3ac4eff615ee280ac9f26419d34cb46941ab31be159  f39r_corr.jpg
bc522ecf6f2c3884199a46fad1f28ad9ba1c11978c9a613c6cc17e0acdf5cf7d  f39r_corr2.jpg
c26d7c850310ef606e84735570f75ccebc5657b452f16ac920c22eb5386aee69  f42r_corr.jpg
ec6e222049d52bf3cb2a1923d37bde89a3675fd633920250f02bdde24d42a757  f50v_corr.jpg
523265249677d878688e61e658e833da54eccd51a255c5433a02dae9e59a3bdc  f79r_corr.jpg
1983e613915210ec7c9f0ec5f044ffe1d2a8f5bef8617ca2c008736bda101b11  f80r_corr.jpg
f08c5f95fe459f84e1b16e1f469cd42a6ce441a383f6e0092b002b13d7987bca  f83r_corr.jpg"""
M={r.split()[1]:r.split()[0] for r in MANIFEST.splitlines()}
BASE='https://voynich.nu/img/clips/'
def image_id(j):return {'f102v2':'f102v-part'}.get(j.split('_')[0],j.split('_')[0])
def read(p):return np.asarray(Image.open(p).convert('L'),dtype=np.float32)
def sat(A):return np.pad(A.astype('d').cumsum(0).cumsum(1),((1,0),(1,0)))
def boxes(A,h,w):return A[h:,w:]-A[:-h,w:]-A[h:,:-w]+A[:-h,:-w]
def prep(A):return A,sat(A),sat(A*A)
def ncc(P,T):
    A,s,q=P;h,w=T.shape
    t=T-T.mean()
    local=boxes(q,h,w)-boxes(s,h,w)**2/t.size
    den=np.sqrt((t*t).sum()*np.maximum(local,1e-10))
    r=signal.fftconvolve(A-180,t[::-1,::-1],mode='valid')/den
    r[local<9*t.size]=-1.
    return r
def resize(X,scale):
    # Area prefilter before subsampling, pixel-centre interpolation.
    if scale<1:
        X=nd.gaussian_filter(X,(1/scale-1)*.4)
    return nd.zoom(X,scale,order=1,mode='nearest',grid_mode=True)
def coarse(A,T):
    h,w=A.shape
    B=A[:h//4*4,:w//4*4].reshape(h//4,4,w//4,4).mean((1,3));p=prep(B)
    pool=[]
    for i in range(10,46):
        t=resize(T,i/80);u,v=t.shape;r=ncc(p,t)
        for _ in range(4):
            y,x=map(int,np.unravel_index(r.argmax(),r.shape));c=float(r[y,x])
            pool.append((c,(x+v/2)*4,(y+u/2)*4,i/20))
            r[max(0,y-u//2):y+u//2+1,max(0,x-v//2):x+v//2+1]=-1
    selected=[]
    for row in sorted(pool,reverse=True):
        if all(abs(row[1]-x)>.50*T.shape[1]*s or abs(row[2]-y)>.50*T.shape[0]*s for _,x,y,s in selected):
            selected.append(row)
        if len(selected)>=5:break
    return selected
def refine(A,T,clue):
    _,cx,cy,s=clue;b,a=A.shape
    hy,hx=np.ceil(np.asarray(T.shape)*(s+.07)/2+18).astype(int)
    y0=max(0,int(cy)-hy);x0=max(0,int(cx)-hx)
    P=prep(A[y0:min(b,int(cy)+hy),x0:min(a,int(cx)+hx)])
    rec=[]
    for z in range(-7,8):
        factor=s+z*.01;t=resize(T,factor);h,w=t.shape
        if any(d<e for d,e in zip(P[0].shape,t.shape)):continue
        r=ncc(P,t);y,x=map(int,np.unravel_index(r.argmax(),r.shape))
        rec.append((float(r[y,x]),int(x+x0),int(y+y0),w,h,round(factor,2)))
    return max(rec) if rec else (-1,0,0,0,0,0.)
def information(locs,match,base):
    c,x,y,w,h,scale=match
    X=x+w/2;Y=y+h/2
    out=[]
    for row in locs:
        l,t,r,b=[int(row[f'ink_{k}']) for k in ['x0','y0','x1','y1']]
        overlap=max(0.,min(r,x+w)-max(l,x))*max(0.,min(b,y+h)-max(t,y))
        if not overlap:continue
        d=(max(l-X,0.,X-r)**2+max(t-Y,0.,Y-b)**2)**.5
        out.append(dict(word=row['word_id'],reading=row['reading'].replace(' ',''),trust=row['trust'],
                        distance=round(float(d),1),coverage_of_frame=round(overlap/(w*h),3)))
    out.sort(key=lambda q:(q['distance'],-q['coverage_of_frame']))
    return dict(xywh=[x,y,w,h],url=base.replace('/full/full/',f'/{x},{y},{w},{h}/full/'),nearby_anchors=out[:3])
def main():
    tags=sorted(set(image_id(j) for j in M))
    photographs(tags)
    with zipfile.ZipFile(MAP) as z:
        page={d['image']:d for d in table(z,'pages')}
        words={tag:[] for tag in tags}
        for d in table(z,'words'):
            if d['image'] in words and d['ink_x0'].isnumeric():words[d['image']].append(d)
    records={}
    for name,sha in M.items():
        p=fetch(DATA/'prod'/'corr'/name,BASE+name,sha,100000)
        tag=image_id(name);A=read(DATA/'raw'/(tag+'.jpg'));T=read(p)
        selected=coarse(A,T)
        best,second,*_=sorted([refine(A,T,c) for c in selected],reverse=True)
        n,runner=best[0],second[0];accepted=n>=.65 and n-runner>=.08
        row=dict(clip=BASE+name,image=tag,corr=round(n,6),other=round(runner,6),scale=best[-1],registered=accepted)
        if accepted:row.update(information(words[tag],best,page[tag]['iiif_image']))
        print(name,n,runner,best[1:],accepted,row.get('nearby_anchors',[])[:1],flush=True)
        records[name]=row
    (ROOT/'corrections.json').write_text(json.dumps(dict(reference=REFERENCE,candidates=records),indent=1,allow_nan=False)+'\n')
if __name__=='__main__':main()


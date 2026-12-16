#!/usr/bin/env python3
"""Independent R76 registration sanity and finite point-jitter sensitivity, not new observations."""
from pathlib import Path
from itertools import product
from collections import Counter
import csv, hashlib, json, re, sys
import numpy as np
from scipy.ndimage import gaussian_filter, label, find_objects
from PIL import Image

O,S,R=map(Path,sys.argv[1:4])
H=lambda a:hashlib.sha256(a.read_bytes()).hexdigest()
assert H(O/'SHA256SUMS')=='12405aefdd53fa0b09b72a2f3b5057127635db5fc9b7128d49a9cba376ef40d1'
for row in (O/'SHA256SUMS').read_text().splitlines():
    v,k=row.split(None,1)
    assert H(O/k.strip())==v,k
for e in csv.DictReader((O/'SOURCES.tsv').open(),delimiter='\t'):
    k=e['name']
    if k=='yale-manifest.json':v=R/'calendar'/k
    elif k.endswith('.txt') and (k.startswith('ZL') or k.startswith('calendar')):v=R/k
    else:v=S/k
    assert v.stat().st_size==int(e['bytes']) and H(v)==e['sha256'],k

V=np.array(Image.open(S/'f28v.jpg').convert('RGB'))
Y=np.array(Image.open(S/'f28r.jpg').convert('RGB'))
vh,vw,_=V.shape; rh,rw,_=Y.shape
reg=json.load(open(R/'calendar/yale-manifest.json'))
ims=reg['items']
manifest_hits=[]
for i,c in enumerate(ims):
    u=c['items'][0]['items'][0]['body']['service'][0]['@id']
    if u.rstrip('/').split('/')[-1] in ('1006128','1006129'):
        manifest_hits.append((i,c['label'],u))
assert len(manifest_hits)==2
rows=list(csv.DictReader((O/'LANDMARKS.tsv').open(),delimiter='\t'))
z=np.array([[int(r[k]) for k in ('v_display_x','v_display_y','r_display_x','r_display_y')]for r in rows],float)
sel=np.array([r['role']=='fit' for r in rows]);Z=z[sel]

def tr(a):
    v=a[:,:2].copy(); q=a[:,2:].copy()
    v=(v-np.array([12,29]))/np.array([624,818])*np.array([vw,vh])
    q=(q-np.array([660,29]))/np.array([624,818])*np.array([rw,rh]); q[:,0]=rw-q[:,0]
    return v,q

def mat(a):return np.c_[a,np.ones(len(a))]
vx,rx=tr(z); a,b=tr(Z)
quad=np.array([[2044,1650],[2005,1606],[2083,1606],[2005,1694],[2083,1694]],float)
Q=mat(quad)
weights=Q@np.linalg.inv(mat(a))
base=Q@np.linalg.solve(mat(a),b)
def bbox(A,pad=0):
    return np.r_[np.floor(np.reshape(A,(-1,2)).min(axis=0)-pad).astype(int),
                 np.ceil(np.reshape(A,(-1,2)).max(axis=0)+pad).astype(int)].tolist()
def combine(qs):
    return np.r_[np.min(qs,axis=0)[:2],np.max(qs,axis=0)[2:]].tolist()

def affine(v):
    return mat(v)@np.linalg.solve(mat(a),b)
def fit_symmetric(do_scale=True):
    # Right page was mirrored by the published display, so return to common handedness for similarity.
    bm=np.c_[rw-b[:,0],b[:,1]]
    X=a-a.mean(axis=0); U=bm-bm.mean(axis=0)
    if do_scale:
        s=(np.sum(X[:,0]*U[:,0]+X[:,1]*U[:,1])+1j*np.sum(X[:,0]*U[:,1]-X[:,1]*U[:,0]))/np.sum(X**2)
        A=np.array([[s.real,s.imag],[-s.imag,s.real]])
    else:A=np.eye(2)
    t=bm.mean(axis=0)-a.mean(axis=0)@A
    def f(p):
        u=np.asarray(p)@A+t
        u[:,0]=rw-u[:,0]
        return u
    return f

def jitter(d):
    sets=[]
    for v in product((-d,d),repeat=12):
        c,e=tr(Z+np.array(v).reshape(Z.shape))
        sets.append(Q@np.linalg.solve(mat(c),e))
    arr=np.array(sets)
    ds=np.linalg.norm(arr[:,0,:]-base[0],axis=1)
    worst=float(ds.max()); hit=int(np.sum(ds>70.))
    return dict(n=len(ds),center_box=bbox(arr[:,0,:]),all_corners_box=bbox(arr[:,1:,:]),
                centers_over_70_px=hit,center_max_dev_px=round(worst,3),q50_q95=np.round(np.percentile(ds,[50,95]),3).tolist())

origbox=bbox(base[1:],70)
altout={}
for k,fn in [('affine',affine),('mirror_rotate_scale_translate',fit_symmetric(True)),('mirror_translate',fit_symmetric(False))]:
    al=fn(quad)
    d=np.linalg.norm(fn(vx)-rx,axis=1)
    altout[k]=dict(centroid=np.round(al[0],3).tolist(),box=bbox(al[1:]),with70=bbox(al[1:],70),
                    fit_error=np.round(d[sel],3).tolist(),test_error=np.round(d[~sel],3).tolist())
out=dict(manifest=manifest_hits,weight_rows=np.round(weights,6).tolist(),
         nearest_target_check_distance_px=round(min(np.linalg.norm(vx[~sel,:]-quad[0,:],axis=1)),3),
         predictors=altout,jitter1=jitter(1),jitter2=jitter(2))
unpad=[origbox,out['jitter2']['all_corners_box']]+[j['box'] for j in altout.values()]
extr70=np.r_[np.array(out['jitter2']['all_corners_box'][:2])-70,np.array(out['jitter2']['all_corners_box'][2:])+70]
pad=[origbox,extr70]+[j['with70'] for j in altout.values()]
boxes={'f28r_baseline':('r',origbox),'f28r_union_unpadded':('r',combine(unpad)),'f28r_union_padded':('r',combine(pad)),
       'f28v_target':('v',(2005,1606,2083,1694)),'f28v_B1_nearby':('v',(1805,1752,1883,1840))}
for i,(x,y) in enumerate([(2005,1518),(2005,1694),(2083,1606),(2083,1694)],1):
    boxes[f'f28v_neighbor{i}']=('v',(x,y,x+78,y+88))

def patch_stats(image,box):
    x,y,u,v=map(int,box); out={}
    for sigma in (5,7,10):
        b=4*sigma
        y0=max(y-b,0);x0=max(x-b,0);x1=u+b;y1=v+b
        q=image[y0:y1,x0:x1]@np.array([.2126,.7152,.0722])
        sm=(gaussian_filter(q,sigma)-q)[y-y0:v-y0,x-x0:u-x0]
        for k in (20,30,40):
            flag=sm>=k
            lab, count=label(flag,structure=np.ones((3,3),int))
            vals=np.bincount(lab.ravel(),minlength=count+1)[1:]
            bboxes=find_objects(lab)
            j=int(np.argmax(vals)) if len(vals) else None
            s=bboxes[j] if j is not None else None
            out[f'{sigma}/{k}']={'max':int(vals[j]) if j is not None else 0,
                  'largest_box':[s[1].start+x,s[0].start+y,s[1].stop+x,s[0].stop+y] if s else None}
    return {'box':list(map(int,box)),'n_pixels':int((u-x)*(v-y)),'stats':out}

out['ink_compare']={k:patch_stats(Y if r=='r' else V,s) for k,(r,s) in boxes.items()}

# Cross-check only the form metadata: nine loci, each is P0 or Pr, no L.
iv={}
for k in ('ZL3b-n.txt','calendar/IT2a-n.txt','calendar/RF1b-er.txt','calendar/GC2a-n.txt'):
    p=R/k
    lines=p.read_text('latin1').splitlines()
    tags=[]
    for t in lines:
        if t.startswith('<f28v.') and '>' in t:
            head=t.partition('>')[0][1:]
            ix,wordtag=head.split(',')
            tags.append((int(ix.split('.')[1]),wordtag[1:]))
    assert len(tags)==9 and dict(tags)[6]=='Pr'
    iv[k]=[lines[0].split()[1],dict(Counter(j for i,j in tags))]
out['ivt_versions']=iv
print(json.dumps(out,indent=2,sort_keys=True))

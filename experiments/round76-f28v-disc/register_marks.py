#!/usr/bin/env python3
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,label,find_objects
import csv,json,re,hashlib,sys
P=Path(__file__).resolve().parent
root=Path(sys.argv[1]) if len(sys.argv)>1 else (P/'inputs')
ivt=Path(sys.argv[2]) if len(sys.argv)>2 else None
im=[np.asarray(Image.open(root/('f28'+face+'.jpg')).convert('RGB')) for face in ['v','r']]
lum=[(v*[.2126,.7152,.0722]).sum(axis=-1) for v in im]
def frame_conv(x,y,side):
    if side=='v':
        return ((x-12)/624*2885,(y-29)/818*3780)
    return ((1-(x-660)/624)*2727,(y-29)/818*3743)
points=list(csv.DictReader((P/'LANDMARKS.tsv').open(),delimiter='\t'))
left=np.array([(*frame_conv(float(z['v_display_x']),float(z['v_display_y']),'v'),1.) for z in points])
right=np.array([frame_conv(float(z['r_display_x']),float(z['r_display_y']),'r') for z in points])
role=np.array([z['role']=='fit' for z in points]); M=np.linalg.lstsq(left[role],right[role],rcond=None)[0]
errs=np.linalg.norm(left@M-right,axis=1)
# At least 70 native px conservative radius + held geometry residual rounded upward + 10 px pointer latitude.
slack=max(70, int(np.ceil(max(errs[~role])/10)*10)+10)
box=(2005,1606,2083,1694); tight=(2022,1629,2066,1671)
def corners(b):
    x,y,u,v=b;return np.array([[x,y,1],[u,y,1],[x,v,1],[u,v,1]])
def bounds(A,slack=0):
    return [*map(int,np.floor(A.min(axis=0)-slack)),*map(int,np.ceil(A.max(axis=0)+slack))]
def area(im,b):x,y,u,v=b;return im[y:v,x:u]
pred=corners(box)@M; mid=corners(tight)@M
regions={'verso_target':(0,box), 'verso_tight':(0,tight), 'verso_disk_blank':(0,(1805,1752,1883,1840)),
         'recto_predicted_core':(1,bounds(mid)), 'recto_predicted_full_with_slack':(1,bounds(pred,slack))}
maps=[gaussian_filter(v,7)-v for v in lum]
def clean(o):
    if isinstance(o,np.ndarray): return np.round(o,3).tolist()
    return o
def measures(a,b):
    Y=area(lum[a],b); sm=area(maps[a],b)
    ps=[1,5,50,95]
    rgb=area(im[a],b)
    q={'box':b,'raw_L_percentile':clean(np.percentile(Y,ps)), 'Ylow_median_diff':float(round(np.median(Y)-np.percentile(Y,5),3)),
       'background_adj_dark_quantiles':clean(np.percentile(sm,[95,98,99,100])),'n_pixels':int(Y.size)}
    for m in (20,30,40):
        Lab,k=label(sm>=m,structure=np.ones((3,3),int))
        cnt=np.bincount(Lab.ravel()); boxes=find_objects(Lab)
        strong=sorted((int(cnt[i+1]),[s[1].start+b[0],s[0].start+b[1],s[1].stop+b[0],s[0].stop+b[1]]) for i,s in enumerate(boxes) if cnt[i+1]>=4)
        q[str(m)]={'pixels':int((sm>=m).sum()), 'n_components_ge4':len(strong),'max_components':strong[-4:][::-1]}
    return q
def sumf(x): return hashlib.sha256(x.read_bytes()).hexdigest()
# Only official IVT files, never treat them as independent photos.
R={};
if ivt:
    for e,n in [('ZL','ZL3b-n.txt'),('IT','calendar/IT2a-n.txt'),('RF','calendar/RF1b-er.txt'),('GC','calendar/GC2a-n.txt')]:
        file=ivt/n
        pp=[(group,line)for group,line in (re.match(r'^<f28v\.([^,>]+)(?:,([^>]+))?>',x).groups()for x in file.read_text('latin1').splitlines() if re.match(r'^<f28v\.([^,>]+)(?:,([^>]+))?>',x))]
        R[e]={'sha256':sumf(file),'loci':[i for i,t in pp], 'classes':{c:sum(bool((t or '').endswith(c))for i,t in pp)for c in ('P0','L0','Lx','Lp','Ls','Pa')}, 'locus_tag_counts':{tag:sum(t==tag for i,t in pp)for tag in dict(pp).values()}}
out={'input_sha':{f:sumf(root/f) for f in ('f28v.jpg','f28r.jpg')},'native_v_to_r':clean(M),
     'independent_rough_holdout_errors_px':{z['id']:round(float(e),3) for z,e in zip(points,errs) if z['role']!='fit'},
     'predicted_recto_center':[round(float(x),3)for x in np.array([2044,1650,1])@M], 'slack_px':slack,
     'contrast_regions':{k:measures(a,b) for k,(a,b) in regions.items()},'published_IVT':R}
print(json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False))


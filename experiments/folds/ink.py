"""Human-read line endpoints and a separate optical crease-strip control.
Pixel coordinates in full IIIF image space, origin upper left, y down. Endpoints
round by 5-15 px and estimate the middle height of each line separately at each
end. Used for large gaps, not paleographic micro-measurements. No OCR or text fit.
"""
from sources import z,path
from layout import *
import re
from PIL import Image,ImageFilter
import numpy as np
from collections import Counter
# (Yale suffix, left edge, right edge, top, bottom). y boundaries allow for scan tilt.
PHYS={
'67r1':(94,170,2520,95,3620),'67r2':(94,2510,4860,135,3630),
'68r1':(96,250,2455,130,3690),'68r2':(96,2455,4500,160,3660),
'68v3':(97,120,3560,175,3670),'68v2':(97,3560,5635,150,3690),
'68v3i':(97,1575,3560,175,3670),'68v3t':(97,120,1575,175,3670)}
# (left x, y, right x, y): entire row across intervening illustrations where present.
POINTS={
 '67r1':[(420,470,2170,465),(440,550,2200,525),(440,640,2210,610),(440,720,2000,685)],
 '67r2':[(2740,2740,4810,2735),(2740,2835,4830,2825),(2740,2940,4790,2930)],
 '68r1':[(445,460,2230,450),(440,545,2210,545),(450,620,2195,630),(465,720,665,700)],
 '68r2':[(2740,455,4340,495),(2765,550,4345,560),(2760,625,4260,625),(2780,690,4365,695),(2780,755,4345,760)],
 '68v3':[(610,355,3130,345),(635,435,3110,405),(655,505,3115,470),(670,570,1215,555)],
 '68v2':[(3730,465,5335,460),(3750,535,5350,530),(3755,605,5350,600),(3755,670,5340,665),(3755,735,5370,730)]}
def get_lines():
    rows={};types={}
    for line in path(z).read_text('latin1').splitlines():
        m=re.match('^<f(6[78][rv][123]|8[56][rv][1-6])\\.(\\d+),.(..)>\\s*(.*)',line)
        if not m:continue
        panel,num,kind,text=m.groups()
        types.setdefault(panel,Counter())[kind]+=1
        if kind=='P0':rows.setdefault(panel,[]).append((int(num),'<%>' in text,'<$>' in text))
    assert {s for s in rows if s[0]=='6'}==set(POINTS)
    obs={}
    for panel in PHYS:
        root=panel.rstrip('it')
        assert len(POINTS[root])==len(rows[root])
        _,a,b,T,D=PHYS[panel]
        obs[panel]=[]
        for (idx,start,end),(xl,yl,xr,yr) in zip(rows[root],POINTS[root]):
            if xl>=b or xr<=a:continue
            def y(x):return ((yl+(yr-yl)*(x-xl)/(xr-xl))-T)/(D-T)
            l=max(xl,a);r=min(xr,b)
            obs[panel].append(dict(loc='f'+root+'.'+str(idx),start=start and l==xl,end=end and r==xr,
                    left=(l-a)/(b-a),right=(b-r)/(b-a),yl=y(l),yr=y(r)))
    return obs,types
def compare(l,r,obs):
    pairs=[]
    for i,j in product(obs.get(l,[]),obs.get(r,[])):
        if (i['yr']>.5)!=(j['yl']>.5) or abs(i['yr']-j['yl'])>.02:continue
        gap=max(i['right'],j['left']);sep=i['end'] or j['start']
        pairs.append(dict(loc=[i['loc'],j['loc']],maximum_gap_fraction=round(gap,5),
                          paragraph_break=sep,strict=gap<=.05 and not sep,loose=gap<=.10 and not sep))
    return dict(n_left=len(obs.get(l,[])),n_right=len(obs.get(r,[])),n_aligned=len(pairs),
        strict=sum(t['strict'] for t in pairs),loose=sum(t['loose'] for t in pairs),pairs=pairs)
def optical():
    # Independent, descriptive check. Exclude a 12-pixel central strip to reduce
    # dark-crease artefacts. Horizontal Gaussian residual threshold and a minimum
    # of 3 dark pixels per column reduce noise; use 3 thresholds before reporting.
    windows={'within_68v3':(97,1575,[(285,366),(377,447),(459,516)]),
             'between_68r1_68r2':(96,2455,[(369,486),(490,578),(580,660)]),
             'between_68v3_68v2':(97,3560,[(378,453),(460,521)])}
    result={}
    for key,(n,x,ys) in windows.items():
        im=Image.open(path('10061'+str(n)+'-full.jpg')).convert('L').crop((x-600,0,x+600,900))
        diff=np.asarray(im.filter(ImageFilter.GaussianBlur(6))).astype('int16')-np.asarray(im,dtype='int16')
        ans=[]
        for top,bt in ys:
            vals={}
            for contrast in (20,28,36):
                good=np.nonzero(((diff[top:bt]>contrast).sum(axis=0)>=3))[0]-600
                a=[-int(v) for v in good if -550<=v<-6];b=[int(v) for v in good if 6<v<=550]
                vals[contrast]=(min(a) if a else None,min(b) if b else None)
            ans.append(dict(region=(top,bt),left_right_nearest_px=vals))
        result[key]=dict(yale=1006100+n,x=x,rows=ans)
    return result
def run():
    obs,types=get_lines()
    data=json.loads((BASE/'layout.json').read_text())
    pairset={}
    for sign in ['current','prepared']:
        for face in ['A','B']:
            label=sign+'/'+face; view=data['q9'][label]
            for mode,item in view.items():
                for l,r in item['possible_facing_pairs']:
                    if '*' in (l+r):continue
                    pairset.setdefault((l,r),[]).append(label+'/'+mode)
    for seq in [('67v2','67v1','68r1','68r2','68r3'),('68v3','68v2','68v1','67r1','67r2')]:
        for l,r in zip(seq,seq[1:]):pairset.setdefault((l,r),[]).append('fully_open_same_side')
    pairs={l+'|'+r:dict(support=src,**compare(l,r,obs)) for (l,r),src in sorted(pairset.items())}
    joins=[k for k,item in pairs.items() if item['strict']>0]
    print('jointly aligned',[(k,v['n_aligned'],v['strict'],v['loose']) for k,v in pairs.items() if v['n_aligned']])
    ctl=compare('68v3t','68v3i',obs)
    print('positive control blindly paired',ctl)
    assert sum(1 for q in ctl['pairs'] if q['strict'] and q['loc'][0]==q['loc'][1])==3
    op=optical();print(op)
    save('ink.json',dict(counts=types,panels=obs,co_visible_pairs=pairs,strict=joins,
            actual_same_line_control=ctl,independent_pixel_check=op,
            warning='No OCR: rough hand-read endpoints. OCR-independent local contrast also sees drawings, shadows and stains.'))
if __name__=='__main__':run()

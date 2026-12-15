#!/usr/bin/env python3
"""Test vertical accommodation of normal text to colored drawings.
Names locate Allen boxes, never to select neighboring paint or outcome.
Aggregate numbers only. No photographs or source transcriptions redistributed."""
from pathlib import Path
import sys,os,itertools,collections as co,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'round2-units'))
from ink import parse
from prepare import *
from scipy import ndimage as nd
import numpy as np
from PIL import Image
CASES='f93r f93v f79r f79v f42r f26r f26v f25v f94r'.split()
HELD={'f10r':2,'f13r':2,'f18r':3,'f22r':3,'f29r':4,'f35r':5,'f44r':6,'f51r':7}
CACHE=DATA/'inkorder'
def native(pg):
    with Image.open(DATA/'raw'/(pg+'.jpg')) as im:return np.asarray(im.convert('RGB'))
def subset(pg):
    with zipfile.ZipFile(MAP) as z:
        names={r['image']:r for r in table(z,'pages')}
        q=parse(transfile('ZL3b-n.txt'))
        rows={p:co.defaultdict(list) for p in pg}
        for w in table(z,'words'):
            p=w['image'];loc=w['locus']
            if p not in rows or loc not in q:continue
            if not all(w[k].isdigit() for k in ['ink_x0','ink_y0','ink_x1','ink_y1']):continue
            x,y,u,v=[int(w[k]) for k in ['ink_x0','ink_y0','ink_x1','ink_y1']]
            if u<=x or v<=y:continue
            rows[p][int(loc.split('.')[1])].append({'word':w['word_id'],'box':[x,y,u+1,v+1]})
        return names,rows
def color(a):
    r,g,b=np.moveaxis(a.astype('i2'),2,0)
    mask=(((g>=r-8)&(g-b>10)&(2*g-r-b>15))|((b>r+6)&(b>g+3)))&((r+g+b)>135)
    return nd.uniform_filter(mask.astype('f'),size=5,mode='constant')>=.5
def closed(mask):
    return nd.minimum_filter(nd.maximum_filter(mask,size=15),size=15)
def r(x):return round(float(x),9)
def stat(mask,box,dy=0):
    x,y,u,v=box
    if (y+dy<0) or (v+dy>mask.shape[0]):return None
    p=mask[y+dy:v+dy,x:u];return int(p.sum()),int(p.size)
def prop(mask,box,dy=0):
    d=stat(mask,box,dy);return d[0]/d[1] if d else 0.
def gather(mask,group,dy=0):
    vals=[stat(mask,q['box'],dy) for q in group]
    if None in vals:return None
    return sum(u for u,v in vals)/sum(v for u,v in vals)
def middle(group):return round(np.median([.5*(q['box'][1]+q['box'][3]) for q in group]))
def color_cases(lookup,groups):
    out={}
    for pg in ('f79r','f94r'):
        m=color(native(pg));g=groups[pg];pool=[];wide=[];byrow={}
        for id,words in g.items():
            if len(words)>=2:byrow[id]=gather(m,words)
            for k in words:
                h,n=stat(m,k['box'])
                pool.append(dict(**k,pixels=h,area=n,proportion=r(h/n)))
                if len(words)>=2:wide.append(pool[-1])
        ordered=sorted(pool,key=lambda q:q['proportion'],reverse=True)
        strongest=sorted(pool,key=lambda q:q['pixels'],reverse=True)
        smallest=min(byrow,key=lambda j:(byrow[j],j));words=sorted(g[smallest],key=lambda x:x['box'][0])
        out[pg]=dict(source=lookup[pg]['iiif_image'],scanned=len(pool),max_fraction=ordered[:5],
            max_area=strongest[:5],restricted_n=len(wide),
            restricted_top=max(wide,key=lambda v:v["proportion"]),least_row=smallest,least_fraction=r(byrow[smallest]),
            middle=words[len(words)//2],row_y=middle(words))
    (ROOT/'contacts.json').write_text(json.dumps(out,indent=1)+'\n')
    for p,b in out.items():print(p,b['max_fraction'][0],b['max_area'][0],b['least_row'],b['middle'])
def gaps(mask,group,id):
    out=[]
    words=sorted(group,key=lambda q:q['box'][0])
    mid=middle(group)
    for A,B in zip(words,words[1:]):
        x=A['box'][2];u=B['box'][0]
        if u-x<12:continue
        y=mid-10;v=mid+11
        gap=prop(mask,[x,y,u,v]);flanks=(prop(mask,A['box'])+prop(mask,B['box']))/2
        out.append(dict(row=id,left=A['word'],right=B['word'],xywh=[x,y,u-x,v-y],
                        in_gap=r(gap),flanks=r(flanks),excess_width=r((gap-flanks)*(u-x))))
    return out
def study(mask,groups):
    usable={j:middle(a) for j,a in groups.items() if len(a)>=2}
    pairs=[(i,i+1,usable[i+1]-usable[i]) for i in sorted(usable) if i+1 in usable and usable[i+1]>usable[i]]
    if not pairs:return dict(pairs=0,n=len(usable),effect=None)
    pitch=float(np.median([k for i,j,k in pairs]))
    rows=[]
    for i,j,h in pairs:
        if h>2.5*pitch:continue
        a,b=groups[i],groups[j];scores=[gather(mask,a),gather(mask,b),gather(mask,a,h),gather(mask,b,-h)]
        if None in scores:continue
        rows.append(dict(upper=i,lower=j,shift=h,actual=r(np.mean(scores[:2])),displaced=r(np.mean(scores[2:]))))
    observations=sum([gaps(mask,groups[k],k) for k in sorted(usable)],[])
    obs=sorted(observations,key=lambda a:a['excess_width'],reverse=True)
    actual=np.mean([u['actual'] for u in rows]);shifted=np.mean([u['displaced'] for u in rows])
    return dict(pairs=len(rows),n=len(usable),pitch=pitch,actual=r(actual),displaced=r(shifted),effect=r(shifted-actual),
                adjacent=rows,wide_painted_gaps=obs[:2],gap_count=len(obs),
                high_gap_count=sum(x['excess_width']>=20 for x in obs))
def stats(v):
    b=np.asarray(v,dtype=float);z=b.mean()
    p=np.asarray(list(itertools.product([-1.,1.],repeat=len(b))))@b/len(b)
    return dict(n=len(b),same=int((b==0).sum()),positive=int((b>0).sum()),mean=r(z),
                extreme=int((p>=z-1e-12).sum()),permutations=len(p),p_upper=r((p>=z-1e-12).mean()))
def summarize(records):
    out={}
    for method in ['base','closed']:
        x={p:r[method] for p,r in records.items() if r[method]['effect'] is not None}
        cs={q:[v['effect'] for p,v in x.items() if HELD[p]==q] for q in sorted(set(HELD.values()))}
        out[method]=dict(leaf=stats([r['effect'] for r in x.values()]),
                         quire=stats([np.mean(v) for v in cs.values() if v]),
                         original=r(np.mean([v['actual'] for v in x.values()])),
                         shifted=r(np.mean([v['displaced'] for v in x.values()])),
                         adjacent_pairs=sum(v['pairs'] for v in x.values()),
                         n_rows=sum(v['n'] for v in x.values()))
    return out
def main():
    CACHE.mkdir(parents=True,exist_ok=True)
    if '--cases' in sys.argv:
        subset_cases=['f79r','f94r']
        photographs(subset_cases);names,groups=subset(subset_cases)
        color_cases(names,groups);return
    photographs(list(HELD));names,groups=subset(HELD)
    s={}
    for p in HELD:
        m=color(native(p));pool=groups[p]
        row=dict(quire=HELD[p],source=names[p]['iiif_image'],sha=names[p]['sha256'],
                 base=study(m,pool),closed=study(closed(m),pool))
        s[p]=row;a=row['base'];print(p,a['n'],a['pairs'],a['effect'],a['wide_painted_gaps'][:1],flush=True)
    t=summarize(s);print(t)
    (ROOT/'layout.json').write_text(json.dumps(dict(items=s,totals=t),indent=1,allow_nan=False)+'\n')
if __name__=='__main__':main()


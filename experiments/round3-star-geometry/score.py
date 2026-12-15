"""Locate marginal stars before reading the paragraph tags; compare predeclared features."""
from pathlib import Path
from collections import Counter
import json,math,statistics as st
from math import comb
STARS=json.loads(Path('margins.json').read_text())
LINES=json.loads(Path('lines.json').read_text())['lines']
TARGET=['f108v','f111r','f111v']
EQUAL=[k for k,g in LINES.items() if sum(r[4] for r in g)==len(STARS[k])]
CONSERV=[k for k in EQUAL if k not in {'f105r','f113r','f114r','f114v','f115r'}]
def assign(ys,stars,tol=.60,dy=0):
    spacing=st.median(y2-y1 for y1,y2 in zip(ys,ys[1:]) if y1 and y2 and y2>y1)
    locked={};ambig=[]
    for j,y in enumerate(stars):
        d,i=min((abs(y+dy-v),i) for i,v in enumerate(ys) if v)
        if d>tol*spacing: continue
        if i in locked:ambig.append(i+1)
        if i not in locked or d<locked[i][0]:locked[i]=(d,j)
    return dict(rows={i+1:dict(star=j+1,error=round(d,2)) for i,(d,j) in sorted(locked.items())},
                pitch=round(spacing,2),duplicate_rows=ambig)
def metadata(k,rows):
    g=LINES[k];med=st.median(t[3] for t in g if t[3] is not None)
    tags=[r[4] for r in g];out=[]
    for j,(n,y,first,x,p,t) in enumerate(g):
        prev=None if j==0 or g[j-1][0]!=n-1 else g[j-1][3]
        blank=None if prev is None else int(med-prev>=100)
        near=int(any(tags[max(0,j-1):j+2]))
        out.append(dict(line=n,tag=p,position=y,initial=t,blank=blank,star=int(j+1 in rows),near=near))
    return out
def convolution(dists,obs):
    t={0:1}
    for dist in dists:
        h=Counter()
        for j,w in dist.items():
            for k,p in t.items():h[k+j]+=w*p
        t=h
    n=sum(t.values())
    return dict(expected=round(sum(i*v for i,v in t.items())/n,4),
                p_upper=float(format(sum(v for i,v in t.items() if i>=obs)/n,'.11g')))
def cycles(d):
    nr=hits=near=nt=0;pg=[]
    for a in d.values():
        v=[i for i,r in enumerate(a) if r['star']]
        nr+=len(v);nt+=sum(t['tag'] for t in a)
        obs=sum(a[i]['tag'] for i in v);hits+=obs;near+=sum(a[i]['near'] for i in v)
        pg.append(Counter(sum(a[(i+s)%len(a)]['tag'] for i in v) for s in range(len(a))))
    return dict(nstars=sum(len(STARS[k]) for k in d),assigned=nr,tagged_total=nt,at_tag=hits,
                at_or_one_off=near,tag_rate=round(hits/nr,5),**convolution(pg,hits))
def contrast(d,name,base):
    aa=ab=ba=bb=0;dist=[]
    for panel in d.values():
        c=Counter()
        for r in panel:
            if not r['position'] or r[name] is None or (not base and r['tag']):continue
            u=r['tag'] if base else r['star'];c[u,r[name]]+=1
        a,b,x,y=c[1,1],c[1,0],c[0,1],c[0,0]
        aa+=a;ab+=b;ba+=x;bb+=y
        m=a+b;u=a+x;v=b+y
        dist.append({z:comb(u,z)*comb(v,m-z) for z in range(max(0,m-v),min(m,u)+1)})
    return dict(positive_treated=aa,treated=aa+ab,positive_comparison=ba,comparison=ba+bb,**convolution(dist,aa))
def sample(allrows,pages):
    d={k:allrows[k] for k in pages}
    return dict(association=cycles(d),
                tag_vs_non={x:contrast(d,x,True) for x in ['initial','blank']},
                non_tag_star_vs_other={x:contrast(d,x,False) for x in ['initial','blank']})
def one(tol=.60,dy=0,pos=1,details=False):
    alignment={k:assign([r[pos] for r in LINES[k]],a,tol,dy) for k,a in STARS.items()}
    notes={k:metadata(k,a['rows']) for k,a in alignment.items()}
    result={g:sample(notes,x) for g,x in [('equal',EQUAL),('strict',CONSERV),('target',TARGET),('all',list(STARS))]}
    if details:
        result['by_panel']={k:sample(notes,[k]) for k in STARS}
        result['aligned']={k:[dict(t,**alignment[k]['rows'][j+1]) for j,t in enumerate(a) if t['star']] for k,a in notes.items()}
    return result
def all_tests():
    return dict(main=one(details=True),narrow=one(.45),wide=one(.8),up=one(dy=-4),down=one(dy=4),first_word=one(pos=2))
if __name__=='__main__':
    out=all_tests()
    Path('results.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    for k,v in out.items():
        print(k,'association',[(g,v[g]['association']['at_tag'],v[g]['association']['assigned'],v[g]['association']['tag_rate']) for g in ['equal','strict','target','all']])
    print('control',out['main']['equal'])
    print('target',out['main']['target'])
    for k in TARGET:print(k,out['main']['by_panel'][k])

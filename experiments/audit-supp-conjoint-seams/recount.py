#!/usr/bin/env python3
"""Non-author audit. Recompute descriptive assertions as exact fractions."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from PIL import Image
import csv,json,re,sys
from itertools import product

def entries(p):
    with p.open(newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def dig(p):return sha256(p.read_bytes()).hexdigest()
def fstr(a):return f'{float(a):.6f}'
def calc(R,I,M):
    data={r['id']:r for r in entries(R/'sources.tsv')}
    for id,t in data.items():
        p=I/(id+'.jpg')
        assert p.stat().st_size==int(t['bytes']) and dig(p)==t['sha256'],id
        with Image.open(p) as im:assert im.size==(int(t['width']),int(t['height'])),id
    assert len(data)==19
    lock='317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309'
    assert dig(M)==lock
    p=json.loads(M.read_bytes())
    def L(t):return next(iter(t['label'].values()))[0]
    def num(t):
        ref=t['items'][0]['items'][0]['body']['id']
        return re.search(r'/([0-9]{6,8})(?:/|\.)',ref)[1]
    roll=[]
    for q in p['items']:
        label=L(q)
        if not re.fullmatch(r'\d+[rv]',label):
            roll.append((label,None)); continue
        roll.append((label,num(q)))
    src={k:[i,n] for i,(k,n) in enumerate(roll)if n}
    for k,v in data.items():
        if not k.startswith('f'):continue
        assert v['url'].split('/')[5]==src[k[1:]][1],(k,v['url'],src.get(k[1:]))
    currently=[('f10v','f11r'),('f33v','f34r'),('f58v','f65r'),('f76v','f77r'),('f78v','f79r'),
               ('f14v','f15r'),('f39v','f40r'),('f82v','f83r')]
    near={l+'|'+r:[src[l[1:]][0]+1,src[r[1:]][0]+1] for l,r in currently}
    assert all(m+n==j for m,j in near.values() for n in [1])
    keys=entries(R/'comparison-key.tsv');ob={i['id']:i for i in entries(R/'observations.tsv')}
    K={i['id']:i for i in keys}
    assert len(K)==len(keys)==len(ob)==33
    C=Counter(q['class'] for q in keys)
    assert C=={'published':3,'published+present':1,'known-internal':1,'matched-genre-cross':8,
               'cross-genre':12,'present-only':4,'map-same':2,'map-swap':2}
    left=['f10v','f33v','f58v','f76v','f78v']
    right=['f15r','f40r','f65r','f83r','f81r']
    assert {(i['left'],i['right'])for i in keys if i['left'] in left and i['right'] in right}==set(product(left,right))
    full=[t for row in entries(R/'READERS.tsv')if row['phase']=='full' for t in row['panels'].split()]
    expected={q['id']for q in keys if q['class']!='cross-genre'}
    assert len(full)==len(set(full))==len(expected)==21 and set(full)==expected
    claimed={q['id']:q['left']+'|'+q['right']for q in keys if q['class'].startswith('published')}
    assert set(claimed)=={'14','16','21','27'}
    assert not any(ob[i]['full_height_owner'].startswith('clear')for i in claimed)
    assert C['map-same']==2 and all(ob[i['id']]['full_height_owner']=='clear_external' for i in keys if i['class']=='map-same')
    assert C['map-swap']==2 and all(ob[i['id']]['full_height_owner']=='weak_template_rival' for i in keys if i['class']=='map-swap')
    g={a['canvas']:{k:int(v) for k,v in a.items() if k not in ('canvas','side')}|{'side':a['side']}
       for a in entries(R/'GEOMETRY.tsv')}
    def relative(n,a,b):
        lo,hi=g[n]['y0'],g[n]['y1']
        return tuple(Fraction(100*(int(x)-lo),hi-lo) for x in (a,b))
    def center(a):return sum(a)/2
    def errorbar(n,delta):
        return Fraction(100*delta,g[n]['y1']-g[n]['y0'])
    def crease(n,y):
        u=g[n]; lo,hi=u['y0'],u['y1']
        xa=[u[k]for k in ('x_y0','x_third','x_twothirds','x_y1')]
        m=Fraction(3)*(y-lo)/(hi-lo)
        j=min(2,m.numerator//m.denominator)
        return xa[j]+(m-j)*(xa[j+1]-xa[j])
    base=entries(R/'mark-normalized.tsv')
    t=[]
    for q,stored in zip(entries(R/'marks.tsv'),base,strict=True):
        x,y=q['left'],q['right'];a=relative(x,q['ly0'],q['ly1']);b=relative(y,q['ry0'],q['ry1'])
        m=center(a)-center(b); old=float(stored['abs_midpoint_delta_pp'])
        assert q['id']==stored['id'] and abs(float(abs(m))-old)<.0050001
        assert [int(abs(m)<=k)for k in (Fraction(3,2),3)]==[int(stored[f'rule_delta_{k}_pp'])for k in ('1.5','3')]
        r={'id':q['id'],'center_abs_delta_pp':fstr(abs(m)),
           'abs_delta_pp_endpoints':{},'signed_inner_mark_gaps_native_px':[]}
        for epsilon in (16,32):
            u=errorbar(x,epsilon)+errorbar(y,epsilon)
            r['abs_delta_pp_endpoints'][str(epsilon)]=[fstr(max(Fraction(0),abs(m)-u)),fstr(abs(m)+u)]
        for i,j,n in [('l',-1,x),('r',1,y)]:
            pos=Fraction(int(q[i+'y0'])+int(q[i+'y1']),2)
            xe=int(q[i+('x0' if j==1 else 'x1')])
            gap=j*(xe-crease(n,pos))
            r['signed_inner_mark_gaps_native_px'].append(fstr(gap))
        t.append(r)
    p_widths=[];g_count=Counter()
    for n,u in g.items():
        w,h=int(data[n]['width']),int(data[n]['height'])
        assert 0<=u['y0']<u['y1']<h
        X=[u[k] for k in ('x_y0','x_third','x_twothirds','x_y1')]
        ss=('V','R') if u['side']=='C' else (u['side'],)
        for q in ss:
            if q=='V':
                p_min,p_max=min(X)-540,max(X)-12
                s_min,s_max=min(X)-530,max(X)+150
            else:
                p_min,p_max=min(X)+12,max(X)+540
                s_min,s_max=min(X)-150,max(X)+530
            assert 0<=p_min<=p_max<w
            clip=max(0,-s_min,s_max-(w-1))
            if clip:
                g_count['eligible_focus_crop_reaches_outside_quadrilateral']+=1
            p_widths.append({'face':n,'side':q,'normal_main_sample_width_native_px':528,
                             'width_percent_canvas':fstr(Fraction(52800,w)),
                             'border_distance_native_range':[p_min,p_max],
                             'possible_focus_overstep_px_with_full_height_range':clip})
    return dict(n_photo_inputs=19,manifest_sha=lock,n_manifest=len(roll),present_adjacency_canvas_ordinals_1based=near,
                comparison= C, full_readers_n=len(full), primary_claimed_4=claimed,non_reread_cross=12,
                candidate_exact_height_bounds=t, width=p_widths)
if __name__=='__main__':
    print(json.dumps(calc(*map(Path,sys.argv[1:])),indent=2,sort_keys=True))

#!/usr/bin/env python3
"""Independent exact-arc audit, not a decipherment or a count of four actual names."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import product
from pathlib import Path
import hashlib,json,math,re,sys,zipfile

P,T,Z,AB,HIMG,CMP=map(Path,sys.argv[1:7])
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
F='fc5fd0ee76c75a1bc250d79e02baaca705d0653ee70592404f8b55039eecbe19'
assert sha(P/'SHA256SUMS')==F
for l in (P/'SHA256SUMS').read_text().splitlines():
    h, f=l.split()
    assert sha(P/f)==h,f
g=json.loads((P/'geometry.json').read_text())
checks={
    'ZL':(T/'ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
    'IT':(T/'structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
    'atlas':(Z,'ab1a2a3d9d559a04412c9c694636c92eedcbcd67dcf467a6bf56312b5af59fc6'),
    'A_B_shared_image':(AB,g['A']['sha256']),
    'other_sheet_H':(HIMG,g['H']['sha256']),
    'W73':(CMP/'W73.jpg','09e9d14d16d3a7290a76da0a06db5cf17ff0dc2953c1b3bb526547d5f8f625f9'),
    'W49':(CMP/'W49.jpg','96fcfe23d3df46f005ef62c0199943009e36cf325a000c58b40c0d29fb6b5986'),
}
for k,(pinned,h) in checks.items():assert sha(pinned)==h, (k,pinned)
with zipfile.ZipFile(Z) as z:
    atlas=json.loads(z.read('data/v1/folio/f86v4.json'))
assert atlas['fields']['words'][:5]==['id','line','bbox','ZL3b','IT2a'] or (
    atlas['fields']['words'][0]=='id' and atlas['fields']['words'][3:5]==['ZL3b','IT2a'])
assert [atlas['width'],atlas['height']]==g['B']['size'] and atlas['service'].endswith('1006229')

def plain(text):
    return re.sub(r'\[[^\]]*\]|@\d+;','?',re.sub(r'<[^>]*>','',text.replace('<->','.').replace('<~>','.')))
def words(text,mode,keep_opaque=False):
    text=plain(text)
    if mode=='split':text=text.replace(',','.')
    if mode=='join':text=text.replace(',','')
    if keep_opaque:
        return [x.strip() for x in text.split('.') if x.strip()]
    return [x.strip()for x in text.split('.') if re.fullmatch(r'[a-z]+',x.strip())]
def comp(w):
    if not isinstance(w,str):return None
    w=plain(w).strip().replace(',','')
    return w if re.fullmatch(r'[a-z]+',w) else None
def ivt(p):
    out={}
    for l in p.read_bytes().decode('latin1').splitlines():
        prefix,sep,txt=l.partition('>')
        if sep and prefix.startswith('<f') and ',' in prefix:
            a,b=prefix[1:].split(',',1)
            m=re.fullmatch(r'(f[0-9]+[rv][0-9]*)\.([0-9]+)',a)
            if not m or len(b)<2:continue
            site=(m[1],int(m[2]))
            assert site not in out
            out[site]=(b[1:],txt.strip())
    return out

def LCS(a,b):
    @lru_cache(None)
    def dp(i,j):
        if i>=len(a) or j>=len(b):return 0
        best=max(dp(i+1,j),dp(i,j+1))
        if a[i] is not None and a[i]==b[j]:best=max(best,1+dp(i+1,j+1))
        return best
    return dp

def placements(a,b):
    opt=LCS(a,b)(0,0)
    ans=[]
    for i,w in enumerate(a):
        if w is None:ans.append(([],True)); continue
        # Removing a single source group independently determines whether an optimal alignment omits it.
        possible=LCS(a[:i]+a[i+1:],b)(0,0)==opt
        eligible=[]
        right=LCS(a,b)
        for j,W in enumerate(b):
            if w!=W:continue
            if LCS(a[:i],b[:j])(0,0)+1+right(i+1,j+1)==opt:eligible.append(j)
        ans.append((eligible,possible))
    return ans

B=g['B']; cx,cy=B['center']; labels='NESW'
def bearing(x,y):return math.degrees(math.atan2(x-cx,cy-y))%360
s=[bearing(*head)for head in B['heads']]
assert math.isclose(sum((s[(i+1)%4]-s[i])%360 for i in range(4)),360)
cuts=[(s[i]+((s[(i+1)%4]-s[i])%360)/2)%360 for i in range(4)]

def circular_intersection(a,b,l,h):
    return any(a + 360*k <= h and b + 360*k >= l for k in [-2,-1,0,1,2])
def arc(x,y,X,Y):
    if x<=cx<=X and y<=cy<=Y:return (0,360)
    pts=sorted(bearing(i,j)for i,j in product((x,X),(y,Y)))
    gaps=[(pts[(i+1)%4]-pts[i])%360 for i in range(4)]
    i=max(range(4),key=gaps.__getitem__)
    beg=pts[(i+1)%4]
    return beg,beg+360-gaps[i]

def area(box,margin):
    if not (isinstance(box,list) and len(box)==4 and box[0]<box[2] and box[1]<box[3]):
        return None,set(range(4)),None
    x,y,X,Y=box
    u,v=(x+X)/2,(y+Y)/2
    r=math.hypot(u-cx,v-cy)
    theta=bearing(u,v)
    l,h=arc(x,y,X,Y)
    if r<790 or r>1170:return None,set(range(4)),[theta,r,l,h]
    mid=min(range(4),key=lambda i: abs((s[i]-theta+180)%360-180))
    roles=set()
    for i in range(4):
        a=cuts[(i-1)%4]
        b=a+(cuts[i]-a)%360
        if circular_intersection(a,b,l-margin,h+margin):roles.add(i)
    assert mid in roles
    return mid,roles,[theta,r,l,h]

r0=area([4667,883,4813,992],0);c0=area([3918,800,4032,856],0)
r8=area([4667,883,4813,992],8);c8=area([3918,800,4032,856],8)
assert r0[0]==1 and r0[1]==r8[1]=={0,1}
assert c0[0]==0 and c0[1]==c8[1]=={0}
D4=list({tuple((i*d+n)%4 for i in range(4))for d,n in product((1,-1),range(4))})

def matches(C):
    best=0
    assigned=[set()for _ in range(4)]
    no=[False]*4
    for full in product(*[[None]+sorted(w)for w in C]):
        active={w for w in full if w is not None}
        if len(active)!=sum(w is not None for w in full):continue
        if len(active)<best:continue
        if len(active)>best:
            best=len(active)
            assigned=[set()for _ in range(4)]
            no=[False]*4
        for i,w in enumerate(full):
            if w is None:no[i]=True
            else:assigned[i].add(w)
    return {'score':best,'unique_words_if_all_optima':{labels[i]:next(iter(t))for i,t in enumerate(assigned)if len(t)==1 and not no[i]}}
def compare(A,BB,filter_unique):
    reduce=lambda x:[ {w for w in q if len(w)>=4 and (not filter_unique or sum(w in s for s in x)==1)}for q in x]
    A=reduce(A);BB=reduce(BB)
    all={''.join(labels[i]for i in orient):matches([a&BB[b]for a,b in zip(A,orient)])for orient in D4}
    v=max(q['score']for q in all.values())
    return {'max':v,'n_best':sum(q['score']==v for q in all.values()),'all':all,'canonical_ESWN':all['ESWN']}
assert matches([set('a'),set('a'),set(),set()])['score']==1
assert matches([set('x'),set('y'),set('z'),set('w')])['score']==4
byring=defaultdict(list)
for r in atlas['words']:
    loc=atlas['lines'][r[1]][0]
    byring[int(loc.rsplit('.',1)[1])].append(r)
out={}
for ee,ai in [('ZL',3),('IT',4)]:
    v=ivt(checks[ee][0])
    A=[Counter([w for n in lines for w in words(v[g['A']['folio'],n][1],'strict')]) for lines in g['A']['role_lines']]
    middles=[Counter(),Counter(),Counter(),Counter()]
    strictstable=[Counter(),Counter(),Counter(),Counter()]
    possible8=[Counter(),Counter(),Counter(),Counter()]
    candidate_boxes={}
    nread=assigned=guaranteed=0
    for l in g['B']['circle_lines']:
        fullwords=words(v[g['B']['folio'],l][1],'strict',True)
        as_at=[comp(rec[ai])for rec in byring[l]]
        perm=placements([comp(w)for w in fullwords],as_at)
        assert len(perm)==len(fullwords)
        for w,(matches0,drop) in zip(fullwords,perm):
            if not re.fullmatch(r'[a-z]+',w):continue
            nread+=1
            details=[area(byring[l][j][2],8)for j in matches0 if j<len(byring[l])]
            known={q[0] for q in details}
            if not details or drop:choices=set(range(4))
            else:
                choices=set.union(*(q[1]for q in details))
                if None not in known and len(known)==1:
                    assigned+=1;middles[next(iter(known))][w]+=1
                if len(choices)==1:
                    guaranteed+=1;strictstable[next(iter(choices))][w]+=1
            for k in choices:possible8[k][w]+=1
            if w in {'oraiin','chdy'}:
                candidate_boxes[w]={'ring':l,'can_be_unassigned':drop,'positions':[byring[l][j][0]for j in matches0],
                    'choice_set':sorted(labels[i]for i in choices)}
    assert (nread,assigned)==((120,120) if ee=='ZL' else (140,129))
    H={}
    for m in ('strict','split','join'):
        H[m]={}
        for i,ns in enumerate(g['H']['role_lines']):
            c=Counter(w for n in ns for w in words(v[g['H']['folio'],n][1],m))
            H[m][labels[i]]={'line_ids':ns,'denominator':sum(c.values()),'known_pair':{w:c[w] for w in ('oraiin','chdy')}}
        assert not any(any(d['known_pair'].values())for d in H[m].values())
    out[ee]={'A_readable_by_section':[sum(q.values())for q in A],
            'B_all_readable':nread,'B_center_assigned':assigned,'B_strict_stable_assigned_under_exact_8deg':guaranteed,
            'B_annotations_for_two_exploratory_candidates':candidate_boxes,
            'center_unique':compare(A,middles,True),
            'exact_8deg_only_stable_unique':compare(A,strictstable,True),
            'exact_8deg_liberal_unfiltered':compare(A,possible8,False),'H_locked_8_rows':H}
    assert out[ee]['center_unique']['max']==3

# Known themes: positive categorical extant labels and deliberately strict geometric control are different.
upper={'ver':0,'estas':2,'autumnus':4,'hiemps':6}
lower={'estas':0,'ver':1,'hyemps':2,'autumnus':3}
def eq_count(a,b):
    return max(sum((n+d*a[w])%8==b[w]for w in a.keys()&b.keys())for n,d in product(range(8),(1,-1)))
season={'set_overlap_literal':len(upper.keys()&lower.keys()),
        'max_fixed_angular_literal':eq_count(upper,lower)}
upper['hyemps']=upper.pop('hiemps')
season.update({'set_overlap_after_one_disclosed_normalization':len(upper.keys()&lower.keys()),
               'max_fixed_angular_after_normalization':eq_count(upper,lower),
               'max_fixed_angular_slots_without_lexical_names':max(len({(n+d*a)%8 for a in upper.values()}&set(lower.values()))for n,d in product(range(8),(1,-1)))})
assert season=={'set_overlap_literal':3,'max_fixed_angular_literal':1,'set_overlap_after_one_disclosed_normalization':4,'max_fixed_angular_after_normalization':1,'max_fixed_angular_slots_without_lexical_names':2}
print(json.dumps({'original_frozen_manifest':F,'inputs_sha256':{k:h for k,(f,h)in checks.items()},
 'sheets_independent_as_units':{'A_equals_B_images':g['A']['image']==g['B']['image'],'H_image_distinct':g['A']['image']!=g['H']['image']},
 'head_rays_deg':s,'sector_cuts_to_next_deg':cuts,
 'box_geometry':{'fields':['center_angle','center_radius','min_rect_corner_angle','max_rect_corner_angle'],
                 'oraiin':{'stats':r0[2],'exact_sectors_without_margin':['N','E'],'exact_sectors_with_8deg':['N','E']},
                 'chdy':{'stats':c0[2],'exact_sectors_without_margin':['N'],'exact_sectors_with_8deg':['N']}},
 'editions':out,'Walters_known_control':season},ensure_ascii=False,indent=2,sort_keys=True))

"""Geometry-only membership. Published transcriptions do not supply semantics."""
from sources import BASE,data,record
from collections import defaultdict
import json,re,math
CENTER={'f67r2':(3690,1470),'f68v2':(4545,1708),'f67r1':(1305,1812)}
GUIDES=(269,299,333,365,397,428,451,493,520,548,579,607,629)
PB_START=(13,16,19,23,26,29,32,35,38,41,44,48,52)
HELD_RAYS={'f68v2':(7,9,10,12,13,15,16,17),'f67r1':tuple(range(8,20))}
CIRC={'f68v2':(6,),'f67r1':(5,6,7)}
def physical(b,c):
    if b is None:return None
    x=(b[0]+b[2])/2-c[0];y=(b[1]+b[3])/2-c[1]
    return math.degrees(math.atan2(x,-y))%360,math.hypot(x,y)
def arc_distance(a,b):return abs((a-b+180)%360-180)
def geobox(name):
    r=json.loads(data(name+'.json'))
    W=defaultdict(list)
    for w in r['words']:W[w[1]+1].append(w)
    return {int(l[0].split('.')[1]):dict(box=l[3],words=W[j+1],shape=l[1]) for j,l in enumerate(r['lines'])}
def fr(a):return a if a>=269 else a+360
def sector(a,keep_boundaries=False):
    a=fr(a)
    if not keep_boundaries and min(abs(a-q) for q in GUIDES)<2:return None
    for i,(l,r) in enumerate(zip(GUIDES,GUIDES[1:])):
        if l<=a<r:return i
    return None
def fit_f67r2(mode='strict'):
    """Map whole native loci only after position check. Can diagnose wrong boxes."""
    T=geobox('f67r2');c=CENTER['f67r2']
    parts=[defaultdict(list) for _ in range(12)];rejected=[];accepted=[]
    for i in range(1,64):
        g=T[i];q=physical(g['box'],c)
        if i<=12:role='red';nominal=i-1;range_r=(1010,1170)
        elif i>=52:role='edge';nominal=i-52;range_r=(390,525)
        else:
            role='body' if g['shape']=='P' else 'detached'
            nominal=next((k for k in range(12) if PB_START[k]<=i<PB_START[k+1]),None)
            range_r=(515,1015)
            if role=='detached':nominal=None
        b=sector(q[0],mode=='margin') if q else None
        admit=q and b is not None and range_r[0]<=q[1]<=range_r[1] and (b==nominal or nominal is None)
        reasons=[]
        if not q:reasons.append('no registered glyph/line box')
        if q and b is None:reasons.append('within 2 deg of a division')
        if q and not range_r[0]<=q[1]<=range_r[1]:reasons.append('outside appropriate radial lane')
        if q and b is not None and nominal is not None and b!=nominal:reasons.append('angle does not agree with expected native running order; no lexical relocation')
        if mode=='native_sensitivity' and nominal is not None:
            b=nominal;admit=True
        h=dict(locus=i,role=role,angle_r=list(map(lambda x:round(x,4),q)) if q else None,
               nominal_sector=1+nominal if nominal is not None else None,physical_sector=1+b if b is not None else None,
               n_boxes=sum(w[2] is not None for w in g['words']),reasons=reasons)
        if admit:
            parts[b][role].append(i);accepted.append(h)
        else:rejected.append(h)
    return dict(fields=[dict(r) for r in parts],accepted=accepted,rejected=rejected)
def read_transcript(name,first=True,split=True):
    r={}
    for row in data(name).decode('latin-1').splitlines():
        m=re.match(r'^<f67r2\.(\d+),(.)(..)>\s*(.*)',row)
        if not m:continue
        n,lead,k,orig=m.groups()
        w=re.sub(r'<[^>]*>','',orig.replace('<->','.').replace('<~>','?'))
        w=re.sub(r'\[([^]]*)\]',lambda m:m[1].split(':')[0 if first else -1],w)
        w=re.sub(r'@(\d+);',lambda m:chr(0xe000+int(m[1])),w)
        w=re.sub(r"[{}!\s]","",w)
        units=re.split('[.,]' if split else '[.]',w if split else w.replace(',',''))
        r[int(n)]=tuple(w for w in units if valid(w))
    return r
def valid(w):
    return bool(w) and '?' not in w and re.fullmatch(r'[a-zA-Z\ue000-\uefff@;\d\']+',w) is not None
def compact(w):
    for k,v in zip(('ckh','cth','cph','cfh','ch','sh'),'KTPFCS'):w=w.replace(k,v)
    return w
def headings_of_held(f,arr,wit=3):
    B=geobox(f);c=CENTER[f]
    # Each word's line/word annotation is used only for the selected actual
    # radial caption. Render variant-aware boxed ring words separately.
    coords={}
    for n in HELD_RAYS[f]:
        g=B[n]
        vals=[physical(x[2],c)[0] for x in g['words'] if x[2]]
        mu=math.degrees(math.atan2(sum(math.sin(math.radians(x)) for x in vals),sum(math.cos(math.radians(x)) for x in vals)))%360
        assert all(arc_distance(a,mu)<8 for a in vals),n
        coords[n]=mu
    res={}
    for ring in arr:
        res[ring]={n:[] for n in coords}
    return B,coords,res
def held(f,rings,w=12,edition=3):
    data0,axes,D=headings_of_held(f,rings,edition)
    neighbors={r:[] for r in rings}
    cover={r:dict(boxed=0,eligible=0,lexical=0,missing=0,off_axis=0,untrusted=0) for r in rings}
    for r in rings:
        for a in data0[r]['words']:
            z=physical(a[2],CENTER[f])
            if z is None:
                cover[r]['missing']+=1
                continue
            cover[r]['boxed']+=1
            n=min(axes,key=lambda p:arc_distance(axes[p],z[0]))
            if arc_distance(axes[n],z[0])>w:
                cover[r]['off_axis']+=1
                continue
            if len([q for q,t in axes.items() if arc_distance(t,z[0])<=w])>1:
                cover[r]['untrusted']+=1
                continue    # intersection of two angular intervals
            cover[r]['eligible']+=1
            v=a[edition]
            if v and not v.startswith('~'):
                zz=re.sub(r'\{([^}]+)\}',r'\1',v)
                if valid(zz):
                    D[r][n].append(zz);cover[r]['lexical']+=1
    Y=[]
    for q in axes:
        labels=[a[edition] for a in data0[q]['words']]
        Y.append([a for a in labels if a and not a.startswith('~') and valid(a)])
    X=[[w for r in rings for w in D[r][q]] for q in axes]
    return dict(label_tokens=Y,proximal_annulus_tokens=X,angles={str(k):round(v,4) for k,v in axes.items()},
                coverage=cover,width=w,transcript_column=edition)
if __name__=='__main__':
    q={m:fit_f67r2(m) for m in ('strict','margin','native_sensitivity')}
    for k,x in q.items():
        for i,F in enumerate(x['fields'],1):print(k,i,F)
        print('out',[(v['locus'],v['role'],v['reasons']) for v in x['rejected']])
    record('membership.json',q)

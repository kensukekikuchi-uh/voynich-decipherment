"""Matching scopes for two printed examples; transcript wildcard sensitivity."""
from inverse import *
from collections import Counter,defaultdict
import math
FILES={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
       'calendar/IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
       'calendar/RF1b-er.txt':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'}
def lines(f):
    for raw in checked(R/f,FILES[f]).decode().splitlines():
        p=re.match(r'^<(f\d+[rv]\d*\.\d+),.([A-Za-z0-9]+)>\s+(.*)$',raw)
        if not p:continue
        loc,typ,body=p.groups()
        # Figure split, paragraph boundary and lexical separators. An annotation
        # never creates an opportunity to join previously separated signs.
        body=re.sub(r'<->|<!star>|<!space>|<%>|<\$>','|',body)
        body=re.sub(r'<[^<>]*>','',body)
        yield loc,typ,body.strip('|')
def splitwords(s,mode='split'):
    return [w for w in re.split(r'[.|,\s]+',s if mode=='split' else s.replace(',','')) if w]
def alternatives(s):
    # Sensitivity only. Enumerate all bracket alternatives, make the characters
    # within ligature braces visible, let a placeholder consume 1..3 EVA chars.
    s=re.sub('@[0-9]+;|[I\']','?',s).replace('{','').replace('}','')
    bits=re.split(r'(\[[^][]*\])',s)
    for a in product(*(c[1:-1].split(':') if c.startswith('[') else [c] for c in bits)):
        t=''.join(a)
        assert re.fullmatch('[a-z.,?|]*',t),t
        yield t
def wildcard(s,w):
    if '?' not in s:return s==w
    return bool(re.fullmatch(s.replace('?','[a-z]{1,3}'),w))
def languages():
    r=audit()
    rep={'first_14':r['free'][ONE]['inverse'],'prefix_14':r['free'][TWO[:-1]]['inverse'],
         'second_B_only':r['free'][TWO]['plus_B_for_s']}
    for pol in ('forced','free'):
        for tag,flt in (('B',True),('any',False)):
            rep[tag+'_'+pol]=sorted({v+g for v,X,s in r[pol]['single_unassigned_sign_only'] for g in X if not flt or s=='B'})
    return rep
def search(f):
    targets=languages()
    words=set(sum(targets.values(),[]))
    bywidth=defaultdict(list)
    for v in sorted(words):bywidth[len(v)].append(v)
    result=defaultdict(lambda:defaultdict(list))
    n=Counter(); profile={}; notes={}
    for loc,typ,s in lines(f):
        fol=loc.split('.')[0]
        if fol not in ('f57v','f68v1','f68v2','f68v3'):continue
        n[fol]+=1
        if loc in ('f57v.1','f68v2.11'):notes[loc]=[typ,s]
        if fol=='f57v':profile[loc]=[typ,len(splitwords(s))]
        def record(w,mode):
            for lab,fam in targets.items():
                if w not in fam or (fol=='f57v')!=(lab=='first_14'):continue
                h=[loc,w]
                if h not in result[lab][mode]:result[lab][mode].append(h)
        for policy in ('split','join'):
            for w in splitwords(s,policy):
                if w in words: record(w,policy)
        # Ignore all dots and commas, never join two sides of an illustration.
        # Leave uncertain tokens opaque (not a literal run of alphabet letters).
        for part in s.split('|'):
            run=re.sub(r'\[[^]]*\]|\{[^}]*\}|@[0-9]+;','!',part).translate({44:None,46:None})
            if not run:continue
            for width,vs in bywidth.items():
                if len(run)<width:continue
                wrap=typ=='Cc' and '|' not in s
                buf=run+run[:width-1] if wrap else run
                for i in range(len(buf)-width+1):
                    w=buf[i:i+width]
                    if w in vs:record(w,'circular' if i+width>len(run) else 'substring')
        if not re.search(r"[^a-z.,|]",s):continue
        for var in alternatives(s):
            for policy in ('split','join'):
                for w in splitwords(var,policy):
                    for width in range(len(w),len(w)+2*w.count('?')+1):
                        for v in bywidth.get(width,[]):
                            if wildcard(w,v):record(v,policy+'_alternative_or_wildcard_line')
    assert n=={'f57v':13,'f68v2':18,'f68v3':19,'f68v1':10},n
    assert result['second_B_only']['split']==result['second_B_only']['join']==[['f68v2.11','oteoys']]
    assert result['first_14']['split']==([] if f=='ZL3b-n.txt' else [['f57v.1','dairol']])
    return dict(loci=n,notes=notes,classes=profile,hits=result)
def clock(c,p):
    return (math.atan2(p[0]-c[0],c[1]-p[1])*6/math.pi)%12
def geometry():
    items={}
    # Native axes, x right, y down. Centers by approximate inspection of the
    # central motifs, local glyph centers and endpoints. Jitter is an analyst
    # sensitivity interval, not a CI for date or time of day.
    for lab,c,p,corners,eps in [
        ('f57v.1',[1738,1446],[830,621],[[788,670],[873,571]],15),
        ('f68v2.11',[4540,1703],[4947,1927],[[4886,1888],[5011,1963]],15),
        ('f68v2.11-star',[4540,1703],[5065,2025],[],15)]:
        bounds=[clock([c[0]+i,c[1]+j],[p[0]+k,p[1]+l]) for i,j,k,l in product([-eps,eps],repeat=4)]
        items[lab]={'center':c,'point':p,'clock':clock(c,p),'along':[[z,clock(c,z)] for z in corners],
                    'corner_range':(min(bounds),max(bounds)),'pm_px':eps}
    return items
if __name__=='__main__':
    print(json.dumps({'editions':{f:search(f) for f in FILES},'geometry':geometry()},indent=2,sort_keys=True))

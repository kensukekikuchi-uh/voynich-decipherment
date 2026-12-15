"""Frozen hypothesis lookup. Python 3.11+ stdlib. No supplied code run."""
from pathlib import Path
from collections import Counter,defaultdict
import sys,os,re,json,zipfile,sqlite3,hashlib,io,unicodedata
from key import key
src=Path(os.environ['VOY_MARG_DATA'])
iv=src
sha=lambda s:hashlib.sha256(s).hexdigest()
for L in Path('sources.txt').read_text().splitlines():
    kind,f,h,url=L.split()
    if kind in ('core','ivtff'):assert sha((src/f).read_bytes())==h,f
normal=lambda t:t if re.fullmatch('[a-z]+',t) else '?'
def history(z):
    rows={}
    for line in z.read('data/voynich_eva_transcription.txt').decode('latin1').splitlines():
        if not line.startswith('<f') or ';H>'not in line:continue
        loc,t=line.split(';H>',1)
        k=tuple(loc[1:].split('.'))
        assert len(k)==3 and k not in rows,k
        # H ! is an alignment pad, * is unreadable, not an automatic deletion.
        t=re.sub(r'\{[^}]*\}', '', t.strip()).replace('!','').strip('-=.')
        rows[k]=[normal(x) for x in re.split(r'[.\-=]+',t)] if t else []
    return rows
def ivt(p,mode):
    rows={}
    for line in (iv/p).read_bytes().decode('latin1').splitlines():
        if not line.startswith('<f'):continue
        m=re.match(r'^<(f\d+[rv]\d*)\.(\w+),(.\w\w)>\s*(.*)',line)
        if not m:continue
        f,n,a,v=m.groups()
        v=re.sub(r'<[^>]*>','',v.replace('<->','.')).replace('{','').replace('}','').strip('.')
        if mode!='hold':v=v.replace(',', '.' if mode=='split' else '')
        # Unknown variants keep one unavailable place. Do not pick a branch.
        v=re.sub(r'\[[^\]]*\]','?',v)
        k=(f,a,n)
        assert k not in rows,k
        rows[k]=[normal(x) for x in v.split('.')] if v else []
    return rows
z2,z4=(zipfile.ZipFile(src/n) for n in ['m30kb2.zip','m30kb4.zip'])
F=key(z2)
def db():
    b=z4.read('translation/voynich_v20_corpus.db')
    con=sqlite3.connect(':memory:')
    con.deserialize(b);con.execute('PRAGMA trusted_schema=OFF');con.execute('PRAGMA query_only=ON')
    R=list(con.execute('SELECT folio,section,paragraph,line_no,position,token_id,eva,decoded_v17,decoded_v20,is_label,meaning_fixed FROM tokens ORDER BY token_id'))
    con.close()
    assert len(R)==36633
    return R,sha(b)
R,sha4=db()
def dbrows(i):
    rows=defaultdict(list)
    for r in R:
        k=(r[0],r[2],str(r[3]))
        assert len(rows[k])==r[4]
        rows[k].append(r[i])
    return rows
def preprocess(mode):
    # Literal transcription of preprocessing semantics, not executable code from distribution.
    rows={}
    for l in z2.read('data/voynich_eva_transcription.txt').decode('latin1').splitlines():
        m=re.match(r'<(f\d+[rv]\d*)\.([A-Za-z]+\d*)\.(\d+);H>\s+(.*)',l)
        if not m:continue
        f,p,n,t=m.groups()
        if mode=='plant':t=t.replace('-{plant}','.')
        t=re.sub(r'\{[^}]*\}', '', t)
        if mode=='book':
            t=re.sub(r'[-=]', ' ', re.sub(r'[*!?]','',t))
            W=[w.strip() for w in t.split('.') if re.fullmatch('[a-z]+',w.strip())]
        else:
            t=re.sub(r'@\d+;','',re.sub(r'<[^>]*>', '', t))
            W=[w for w in re.sub('[^a-zA-Z.]','',t).lower().split('.') if w]
        if W:
            k=f,p,str(int(n))
            assert k not in rows
            rows[k]=W
    return rows
def decode(rows):
    return {k:[F(w) if w!='?' else '?' for w in ws] for k,ws in rows.items()}
from geometry import main as geo
geo1=geo()
assert json.loads(json.dumps(geo1))==json.load(open('geometry.json'))
target='pha phatha tara kha galeda tula tasa agada tada teda kuda atuda tasea kulada kudala'.split()
# Manual assignment AFTER examining shapes. Objects themselves registered before looking up terms.
# H star id -> (unified version locus, geometrical star id)
# No ID or mapping given to blind readers. Some assignments cannot be confirmed from exact glyphs.
hToU=[12,17,36,21,31,13,10,9,22,27,16,32,11,28,33,20,34,18,35,8,25,26,14,15,24,19,30,29,23]
uToP=[1,2,3,5,7,4,8,9,10,11,6,15,16,17,18,13,12,14,19,22,23,20,21,24,28,25,26,27,29]
assert sorted(hToU)==list(range(8,37)) and sorted(uToP)==list(range(1,30))
def item(k):
    p,n=k[1],int(k[2])
    if p=='S':return 'S%02d'%uToP[hToU[n-1]-8]
    if p.endswith('Ls'):return 'S%02d'%uToP[n-8]
    if p=='X' or p.endswith('Pb'):return 'X'
    if p=='Y' or p.endswith('Cc'):return 'Y'
    if p=='P' or p.endswith('P0'):return 'P'
    raise ValueError(k)
def panel(rows):return {k:z for k,z in rows.items() if k[0]=='f68r1'}
def compare(rows,out=None):
    rows=panel(rows)
    if out is None:out=decode(rows)
    sub={x:[] for x in target}
    groups=Counter();at=Counter();nq=0
    for k,xx in rows.items():
        obj=item(k)
        for j,eva in enumerate(xx):
            groups[obj[:1]]+=1
            w=out[k][j]
            nq+=w=='?'
            if w in sub:
                sub[w].append([obj,'.'.join(k[1:]),j+1,eva])
            if obj=='S18':at[(eva,w)]+=1
    return {'by_role':dict(groups),'unread':nq,'exact':sub,'central_star':list(at)}
# Audit proposed observations against author version and source alignment, not a proposal of this key.
orig=preprocess('orig'); h=history(z2)
assert dbrows(6)==orig
assert all(int(len(orig[r[0],r[2],str(r[3])])==1)==r[9] for r in R)
F2=decode(orig);F4=dbrows(7)
full_diff=sum(w!=v for k,ws in F2.items() for w,v in zip(ws,F4[k]))
assert full_diff==5 and panel(F2)==panel(F4)
raw=z2.read('data/voynich_eva_transcription.txt').decode('latin1')
assert all(x in raw for x in ['Labels on 29 stars','face in sun','face in moon'])
assert "len(words) == 1" in z2.read('scripts/build_database.py').decode()
with zipfile.ZipFile(src/'m30supp6.zip') as sup:
    lines=sup.read('supplementary/COSMO_EXHAUSTIVE_ANALYSIS.md').decode().splitlines()
    assert all(f'`{x}`' in '\n'.join(lines[155:193]) for x in target)
body=(src/'m30paper7.md').read_text().splitlines()
assert 'galeda' in body[780] and 'f68r1' in body[780]
def flags():
    by=Counter()
    for r in R:
        if r[0]=='f68r1':by[r[2],r[9]]+=1
    return sorted([[k,t,n] for (k,t),n in by.items()])
assert flags()==[['P',0,27],['S',1,29],['X',1,3],['Y',0,5]]
V={'db17':compare(dbrows(6),dbrows(7)),'db20':compare(dbrows(6),dbrows(8)),
   'H':compare(h),'V2-direct':compare(orig),'V2-plant':compare(preprocess('plant')),'V2-book':compare(preprocess('book'))}
ivs={}
for f in ['ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt']:
    for mode in ['hold','split','join']:
        a=panel(ivt(f,mode))
        V[f[:2]+'-'+mode]=compare(a)
        if mode=='hold':ivs[f[:2]]=a
def starwords(rows):
    return {item(k):ws for k,ws in panel(rows).items() if item(k).startswith('S')}
A=starwords(h);B=starwords(ivs['IT'])
assert A==B
def counts(d):
    return {k:len(v) for k,v in d['exact'].items()}
data={'db_sha':sha4,'V2_vs_V4_V17_whole_diff':full_diff,'is_label_in_db':flags(),
      'logical_rows':{a:sum(k[1]==a for k in panel(orig)) for a in 'PSXY'},
      'summary':{name:counts(d) for name,d in V.items()},'by_witness':V,
      'exact_stars_vs_h':{name:sum(x==starwords(d).get(tag) for tag,x in A.items()) for name,d in ivs.items()},
      'star_Ls_crosswalk':[['S.'+str(i+1),u,'S%02d'%uToP[u-8]]for i,u in enumerate(hToU)]}
for k in ['db17','db20','ZL-hold','IT-hold','RF-hold','VT-hold']:
    d=V[k]
    data[k+'_star_target_counts']={x:sum(t[0].startswith('S') for t in v)for x,v in d['exact'].items()}
    assert d['central_star'][0][0]=='ofcheor'
    if k!='db20':
        for x,obj in zip(target[:4],['S24','S11','S19','S17']):
            assert [v[0] for v in d['exact'][x]if v[0]!='P']==[obj]
for o in ['S24','S11']:
    m=geo1['stars'][o]
    assert all(d>2*geo1['faces'][z][2]for d,z in m['to_faces'])
assert geo1['stars']['S29']['clock_degrees']==152
print(json.dumps(data,indent=1,ensure_ascii=False))

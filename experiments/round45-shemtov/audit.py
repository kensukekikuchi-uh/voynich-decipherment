"""Independent, offline parser for the frozen public 'Test 3' (no publisher code run)."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib,os,re,json,zipfile
D=Path(os.environ.get('VOY_MARG_DATA','.'))
A=os.environ.get('SC_VER','71f2f3c91e9113d285ab21e024f1dd70c1f43c44')
B='59472f00905ad923258bf529ea1420b35694ffa3'
def sha(x): return hashlib.sha256(x).hexdigest()
def arc(name,h):
    p=D/name
    assert sha(p.read_bytes())==h,p
    return zipfile.ZipFile(p)
a=arc(os.environ.get('SC_ARCH',A+'.zip'),json.loads(Path('versions.json').read_text())[A])
b=arc('m43repo.zip','19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870')
def z(name):return a.read('voynich-decoded-'+A+'/'+name).decode()
def alt(s):return b.read('voynich-'+B+'/data/corpus/'+s+'.txt')
code=z('tools/shem-tov-match.js')
article=z('publication/17-hebrew-hypothesis.md')
assert '41 exact consonantal matches + 161 close matches' in article and 'otariin/otairin | #.TRN' in article and 'otaramy | .T."RMY' in article
g=json.loads(z('tools/glossary-export.js').split('=',1)[1].strip().rstrip(';'))
entries=json.loads(z('tools/shem-tov/shimmush-entries.json'))
docs=['shimmush_list1','sefer_almansur','bos_hajek_oxford','arabic_romance_vatican']
raw=z('tools/eva-data/eva_takahashi.txt')
assert raw.encode()==alt('IT2a-n')
occ=defaultdict(list)
def parse(line):
    m=re.match(r'^<(f\d+[rv]\d?\.\d+),[^>]+>\s+(.+)',line)
    if not m:return
    c=re.sub(r'\{[^}]*\}','',re.sub(r'<[^>]*>','',m[2].replace('<%>','').replace('<$>','').replace('<->','.')))
    return m[1],[w.strip() for w in re.split(r'\.+',c.strip()) if w.strip()]
def tokenize(w): return re.findall(r'cth|cph|cfh|ckh|sh|ch|ii|ee|.',re.sub(r'[.<>%$\s]','',w))
def gloss(w):
    if g.get(w):return g[w]
    t=''.join(s for s in tokenize(w) if s not in {'cth','cph','cfh','ckh'})
    return g.get(t)
def pho(w):return ''.join({'ch':'KH','ee':'I','ii':'I'}.get(x,x.upper()) for x in tokenize(w))
def strip(s):return re.sub('[AEIOU]','',s)
def hebrew(s):return re.sub(r'''[AEIOU"'#. ̆Ŝ\s]''','',s.upper())
def one(u,v):
    if len(u)==len(v):return sum(x!=y for x,y in zip(u,v))==1
    if abs(len(u)-len(v))!=1:return False
    if len(u)<len(v):u,v=v,u
    return any(u[:i]+u[i+1:]==v for i in range(len(u)))
for line in raw.split('\n'):
    parsed=parse(line)
    if not parsed:continue
    key,words=parsed
    for i,w in enumerate(words,1):
        t=re.sub(r'[<>%$?*!{}\[\]()]','',w).strip()
        if len(t)>=2:occ[t].append(f'{key}:{i}')
res={w:(pho(w),strip(pho(w))) for w in occ if len(w)>=3 and not gloss(w)}
tested={};counts=Counter();pairs=[];types=defaultdict(set);kinds=defaultdict(set)
for doc in docs:
    for j,e in enumerate(entries.get(doc,[]),1):
        h=e.get('hebrew','')
        if not h or len(h)<3:continue
        t=re.sub('[^A-Z]','',h.upper())
        if len(t)<3 or t in tested:continue
        u=hebrew(h)
        tested[t]=(doc,j,u)
        if len(u)<2:continue
        for w,(p,s) in res.items():
            if t==p:what='phonetic'
            elif len(s)>=3 and s==u:what='exact'
            elif len(s)>=4 and len(u)>=4 and one(s,u):what='near'
            else:continue
            counts[what]+=1
            types[what].add(w);kinds[what].add(u)
            if s in {'TRMY','TRN'} or u in {'TRMY','TRN'}:pairs.append((what,doc,j,u,w))
witness={}
for tx in ('IT2a-n','ZL3b-n','RF1b-e'):
    f=alt(tx).decode('utf8','replace')
    lines={x[0]:x[1] for l in f.split('\n') if (x:=parse(l))}
    witness[tx]={'sha256':sha(alt(tx)),'f1r.12:3':lines['f1r.12'][2],'f8r.11:last':lines['f8r.11'][-1],
                 'f86v6.35:1-4':lines['f86v6.35'][:4],'f99v.1':lines['f99v.1']}
choices={}
for u in ('TRN','TRMY','TYTRMY','TYTRMNY','YTRN'):
    choices[u]={'exact_residue':{w:occ[w] for w,(p,s) in res.items() if s==u},
                'all_distinct':sorted(w for w in occ if strip(pho(w))==u),
                'entries':[v[:2] for v in tested.values() if v[2]==u]}
# Editorial readings: Bos et al. 2011, p240 Tet 2, p387 Ayin 15 + apparatus no.27
check={}
for symbol,s in [('Ṭ2','éîøà èéè'),('ʿ15','ïøèò'),('ʿ15 O','ïøèéò')]:
    h=s.encode('latin-1').decode('cp1255')[::-1]
    c=h.translate(str.maketrans({'ט':'.T','י':'Y','א':'"','ר':'R','מ':'M','ע':'#','ן':'N'}))
    check[symbol]=[h,c,hebrew(c)]
assert check['Ṭ2'][2]=='TYTRMY' and check['ʿ15'][2]=='TRN' and check['ʿ15 O'][2]=='YTRN'
out={'commit':A,'glossary_size':len(g),'inputs':{n:sha(z(n).encode()) for n in ['tools/shem-tov-match.js','publication/17-hebrew-hypothesis.md','tools/shem-tov/shimmush-entries.json','tools/glossary-export.js']},
'entries':{d:len(entries.get(d,[])) for d in docs},'tested_unique_ASCII':len(tested),'usable_after_filter':sum(len(v[2])>=2 for v in tested.values()),
'vms_candidates':len(res),'residue_all_types':sum(not gloss(w) for w in occ),'all_clean_types':len(occ),'pairs':dict(counts),'n_skeletons':{k:len(v) for k,v in kinds.items()},'n_forms':{k:len(v) for k,v in types.items()},'pairs_in_scope':pairs,'witness':witness,'choices':choices,'ed':check}
print(json.dumps(out,ensure_ascii=False,indent=2))

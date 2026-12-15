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
def read_edition(n):
    import xml.etree.ElementTree as E
    root=E.fromstring(zipfile.ZipFile(src/f'm36z{n}.odt').read('content.xml'))
    out={}
    for a in root.iter():
        if not a.tag.endswith('}p'):continue
        v=''.join(a.itertext()).strip()
        m=re.match(r'^\[line (\d+)\]',v)
        if m:
            out[int(m[1])]=unicodedata.normalize('NFC',v[m.end():])
    return out
def external():
    a=read_edition(3592361)
    b=read_edition(3824419)
    c=read_edition(3824468)
    assert 'pas-havuruddekā' in a[1] and 'pas tulābhārayak' in a[2]
    assert 'piḷima-pasakin' in b[3]
    # Retain the editorial brackets. biju-vaṭa-yāḷak is not the isolated word for one.
    sinh=re.findall(r'biju-([^- ]+)-yāḷak',b[12]+b[13])
    assert sinh==['vaṭa','[sa]','pass','doḷos']
    assert 'Paraṇa-Badalagoḍin biju-pass-yāḷak' in b[13]
    # Parenthesized line stitching restricted to this particular split.
    tamil=c[3]+' '+c[4][:-1]+c[5][1:]
    tam=re.findall(r'([^＝ -]+) yā[ḷl]att',tamil)
    assert tam==['oru','āṟu','añju','paṉṉiraṇḍu'],tam
    assert 'Paḻaiya-Vadalagoḍaiyil añju' in tamil
    return {'sinhala_biju_fields':sinh,'tamil_quantities':tam,'residual_if_restored_six':12-1-6,
            'sinhala_5_comparison':sinh[2],'tamil_5_comparison':tam[2],'training':['pas-','pas '],
            'copper_manual_check':'see READERS.md'}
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
def ast(f):return 57<=int(re.search(r'\d+',f)[0])<=66
terms='pha pada makha'.split()
diagnostic='pas pass pasakin paha pasa passa'.split()
def scan(rows,out=None):
    if out is None:out=decode(rows)
    def group(select):
        a=Counter();E=Counter();loc=[];n=0;h=0
        for k,ws in rows.items():
            if not select(k[0]):continue
            sub=out[k];h+=1;n+=len(ws);a.update(sub);E.update(ws)
            if k[0]=='f65v':
                for j,x in enumerate(sub):
                    if x in terms or x.startswith(('pha','makha')):loc.append(['.'.join(k),j+1,ws[j],x])
        return {'line_ids':h,'slots':n,'unclear_slots':E['?'],'EVA_cphy':E['cphy'],
                'outputs':{x:a[x] for x in terms+diagnostic}},loc
    whole,_=group(lambda f:True);zone,_=group(ast);leaf,hits=group(lambda f:f=='f65v')
    dxy=[];t3=[];pairs=Counter()
    for k,sub in out.items():
        for i,w in enumerate(sub):
            if w=='pha':
                for j,q in enumerate(sub):
                    if q=='pada':dxy.append(['.'.join(k),i+1,j+1,abs(i-j)-1])
            if i+1<len(sub) and w in terms and sub[i+1] in terms:pairs[w+'.'+sub[i+1]]+=1
        if set(terms)<=set(sub):t3.append('.'.join(k))
    return dict(all=whole,ASTRO_by_folio=zone,f65v=leaf,local_hits=hits,
                adjacent_pairs_whole={x+'.'+y:pairs[x+'.'+y] for x in terms for y in terms if x!=y},
                pha_pada_same_line_all=dxy,three_same_line_all=t3)
h=history(z2)
old,plant,book=(preprocess(mode) for mode in ['orig','plant','book'])
assert old==dbrows(6)
assert all(ast(r[0])==(r[1]=='ASTRO') for r in R)
changed=[k for k in set(old)|set(plant) if old.get(k)!=plant.get(k)]
g=decode(old)
db17=dbrows(7)
db20=dbrows(8)
N=lambda D:sum(map(len,D.values()))
vocab=[l.split('\t') for l in z2.read('data/decoded_vocabulary.tsv').decode().splitlines() if len(l.split('\t'))>15 and l.split('\t')[2]=='pha']
assert all('පහ' in r[13] and 'UNCERTAIN' in r[15] and 'paha' in r[15] for r in vocab)
res={'inscriptions':external(),'db4_sha256':sha4,
     'db7_manifest_sha256':re.search(r'DB SHA256:\*\* ([a-z0-9]{64})',(src/'m30manifest7.md').read_text())[1],
     'vocab_V2_pha':[[int(r[0]),r[1],int(r[3]),r[11],F(r[1])] for r in vocab],
     'db4_five_astro':[[r[5],r[0],r[2],r[3],r[4]+1,r[6],r[7],r[8]] for r in R if ast(r[0]) and re.search(r'\bfive\b',r[10] or '',re.I)],
     'db4_astro_leafset':sorted({r[0] for r in R if ast(r[0])}),
     'h_to_db4_locations':N(old),'retokenized':N(plant),'changed_line_ids':len(changed),
     'db4_v17_string_differences':sum(w!=r for k,ws in g.items() for w,r in zip(ws,db17[k])),
     'literal_effects_local':[['.'.join(k),[(i+1,w,F(w)) for i,w in enumerate(old[k]) if w not in plant[k]],
                    [(i+1,w,F(w)) for i,w in enumerate(plant[k]) if w not in old[k]]] for k in sorted(changed) if k[0]=='f65v'],
     'variants':{'DB4_V17':scan(old,db17),'DB4_V20':scan(old,db20),'DbBuild':scan(old,g),
                 'DbBuildPlant':scan(plant),'TranslateBook':scan(book),'H_cautious':scan(h)}}
for p in ['ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt']:
    for mode in ('hold','split','join'):
        res['variants'][p[:2]+'_'+mode]=scan(ivt(p,mode))
if __name__=='__main__':print(json.dumps(res,ensure_ascii=False,indent=2))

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
z2,z4,z6,dp=(zipfile.ZipFile(src/n) for n in ['m30kb2.zip','m30kb4.zip','m30supp6.zip','m30dp.zip'])
first=key(z2)
H=history(z2)
D={}
# Author locations. Separate published claims from transcribed material.
target=['f11r','f20v','f23r','f23v','f50r','f99r']
main='tshol'
other_words=['otshol','tsholdy','pshol']
def gloss(w):
    if not w or w=='?':return None
    return first(w)
def find(rows):
    flattened=[(f,c,n,i,w) for (f,c,n),ws in rows.items() for i,w in enumerate(ws,1)]
    return {
        'loci':{word:[f'{f}.{n},{c}:{i}' for f,c,n,i,w in flattened if w==word] for word in [main,*other_words]},
        'f8r_open':[w for f,c,n,i,w in flattened if f=='f8r' and n=='1' and i==1 and 'P' in c],
        'tamula_v17':[(f'{f}.{n},{c}:{i}',w) for f,c,n,i,w in flattened if gloss(w)=='tamula'],
        'tamulada_v17_f99r':[(f'{f}.{n},{c}:{i}',w) for f,c,n,i,w in flattened if f=='f99r' and gloss(w)=='tamulada'],
    }
D['held_variants']={'H':find(H)}
for p in ('ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt'):
    for mode in ['hold','split','join']:
        D['held_variants'][p+':'+mode]=find(ivt(p,mode))
D['V17']={w:first(w) for w in [main,*other_words]}
D['paragraphs']={}
for f,n,i in zip(target,[1,5,6,6,3,15],[1,1,1,1,1,5]):
    l=next(l for l in (iv/'ZL3b-n.txt').read_bytes().decode('latin1').splitlines() if l.startswith(f'<{f}.{n},'))
    assert ivt('ZL3b-n.txt','hold')[f,l.split(',')[1][:3],str(n)][i-1]==main
    D['paragraphs'][f]={'line_ZL':n,'token_after_ignoring_markup':i,'at_ZL_paragraph_start':('<%>' in l and i==1),'explicit_gap': '<!gap>' in l}
db4=z4.read('translation/voynich_v20_corpus.db')
conn=sqlite3.connect(':memory:');conn.deserialize(db4)
conn.execute('PRAGMA trusted_schema=OFF');conn.execute('PRAGMA query_only=ON')
Q='''SELECT folio,section,paragraph,line_no,position,token_id,eva,decoded_v17,decoded_v20,is_label,meaning_fixed FROM tokens ORDER BY token_id'''
R=[list(x) for x in conn.execute(Q)]
conn.close()
def indicator(row):
    # Boolean, not a verbatim copy of a glossary.
    return bool(re.search(r'\bbetel\b|\bpiper betle\b',row[10] or '',re.I))
D['bundled_DB']={'sha256':sha(db4),'rows':len(R),
'declared_sha_in_manifest':re.search('DB SHA256:.. ([0-9a-f]{64})',(src/'m30manifest7.md').read_text()).group(1)}
D['supplement_filename']={}
for container,z in [('z4',z4),('z6',z6)]:
    D['supplement_filename'][container]=[name for name in z.namelist() if 'canonical_plant_identifications' in name.lower()]
    for nest in (n for n in z.namelist() if n.lower().endswith('.zip')):
        pack=zipfile.ZipFile(io.BytesIO(z.read(nest)))
        D['supplement_filename'][nest]=[n for n in pack.namelist() if 'canonical_plant_identifications' in n.lower()]
def summarize(rows):
    return {'n':len(rows),'distinct_folios':len({r[0] for r in rows}),'section':dict(sorted(Counter(r[1] for r in rows).items())),'folio_list':sorted(set(r[0] for r in rows)) if len(rows)<=25 else None,'label':sum(r[9] for r in rows)}
D['matches']={}
for i,n,k in [(6,'eva','tshol'),(7,'v17','tamula'),(8,'v20','tamula')]:
    for m in ('whole','includes'):
        D['matches'][n+'_'+m]=summarize([r for r in R if (r[i]==k if m=='whole' else k in (r[i] or ''))])
D['matches']['gloss_contains_betel']=summarize([r for r in R if indicator(r)])
D['matches']['pair']=summarize([r for r in R if r[6]==main and r[7]=='tamula'])
D['b_diagnostic']={}
for i in [7,8]:
 D['b_diagnostic'][str(i)]=dict(nonempty=sum(bool(r[i]) for r in R),has_b=sum('b' in (r[i] or '').lower() for r in R),tambula=sum('tambula' in (r[i] or '') for r in R))
D['subset_columns']=['folio','section','paragraph','line','position_zero_based','token_id','EVA','DB-V17','DB-V20','is_label','betel_gloss','root_gloss','recompiled_V17']
D['subset']=[r[:10]+[indicator(r),'root' in (r[10] or '').lower(),first(r[6])] for r in R if (r[0]=='f8r' and r[3]==1 and r[4]==0) or 'tshol' in (r[6] or '') or 'tamula' in (r[7] or '') or 'tamula' in (r[8] or '') or indicator(r)]
D['exact_label_in_pharma']=[r[5] for r in R if r[1]=='PHARMA' and r[9] and r[7]=='tamula']
D['f8r_all']=[r[5] for r in R if r[0]=='f8r' and (r[7]=='tamula' or indicator(r))]
D['DPD_folded_headwords']={}
dpwords=[l.split(',',1)[0].split()[0] for l in dp.read('dpd.txt').decode().splitlines() if l and not l[0].isspace() and ',' in l and l.split(',',1)[0].strip()]
def shorten(w):
    return w.lower().translate(str.maketrans('āīū','aiu'))
for t in ['tamula','tambula','tambuli']:
 D['DPD_folded_headwords'][t]=sorted(set(x for x in dpwords if shorten(x)==t))
D['DPD_folded_headwords_note']='tambuli added from the independent printed glossary; explanatory only.'
assert D['matches']['pair']['folio_list']==sorted(target)
for k,v in D['held_variants'].items():
 print(k,len(v['loci'][main]),v['f8r_open'],v['tamulada_v17_f99r'])
print(D['DPD_folded_headwords'],D['matches']['pair'],D['b_diagnostic'])
Path('audit.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')

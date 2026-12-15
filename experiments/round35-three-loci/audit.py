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

from itertools import groupby
import ast
A=['q-cera','kena','ch-asa']
B=['tusa','ch-esa','era','sena','ch-ea']
limit=[2,3,2,1,2]
def vec(W):
    return [W.count(x) for x in B]
def passes(W,loose=False):
    v=vec(W)
    return all(a>=b for a,b in zip(v,limit)) and (loose or v[:3]==limit[:3])
def starts(W):
    return [[i+1,j+1,k+1] for i,a in enumerate(W) if a==A[0]
        for j,b in enumerate(W) if b==A[1] and j>=i+2
        for k,c in enumerate(W) if c==A[2] and k>j]
def subset(M,f):
    return [(k,W) for k,W in M.items() if k[0]==f]
def loc(k):
    return '.'.join(map(str,k))
def positions(M,E,f,t):
    return [[loc(k),i+1,E[k][i],w] for k,W in subset(M,f) for i,w in enumerate(W) if w in t]
def summary(M,E):
    Q=[[loc(k),i+1,E[k][i]] for k,W in M.items() for i,w in enumerate(W) if w==A[0]]
    U=subset(M,'f55r')
    V=subset(M,'f73r')
    V1=[(k,W)for k,W in V if k[1]in ('R1','R2','R3','@Cc')]
    V2=[w for k,W in V1 for w in W]
    V3=[w for k,W in V for w in W]
    return {'all_q_cera':Q,'f55r':positions(M,E,'f55r',A),
        'f55r_ordered':[[loc(k),a]for k,W in U if (a:=starts(W))],
        'f55r_same_row_any_order':[loc(k)for k,W in U if set(A)<=set(W)],
        'f55r_l4w4':[E[k][3] for k,W in U if str(k[2])=='4' and len(W)>=4],
        'f73r':{'rings':[[loc(k),len(W),W.count('?'),vec(W)]for k,W in V1],
         'test':[loc(k) for k,W in V if passes(W)],
         'relaxed':[loc(k) for k,W in V if passes(W,True)],
         'rings_combined':vec(V2),'rings_only_exact':passes(V2),
         'face':vec(V3),'face_exact':passes(V3),'face_relaxed':passes(V3,True)},
        'f116r_ch_esa':positions(M,E,'f116r',['ch-esa']),
        'f116r_18_included':any('ch-esa'in W and str(k[2])=='18' for k,W in subset(M,'f116r'))}
def run(E):
    return summary({k:[F(w) if w!='?' else '?' for w in W]for k,W in E.items()},E)
F=key(z2);H=history(z2)
D={'order':B,'minimum':limit,'H':run(H),'iv':{}}
for line in Path('sources.txt').read_text().splitlines():
    k,fn,h,_=line.split()
    if k=='ivtff':
        D['iv'][fn]={m:run(ivt(fn,m)) for m in ['hold','split','join']}
db4=z4.read('translation/voynich_v20_corpus.db')
conn=sqlite3.connect(':memory:'); conn.deserialize(db4)
conn.execute('PRAGMA trusted_schema=OFF'); conn.execute('PRAGMA query_only=ON')
R=list(conn.execute('SELECT folio,section,paragraph,line_no,position,token_id,eva,decoded_v17,decoded_v20,is_label,meaning_fixed FROM tokens ORDER BY token_id'));conn.close()
def pack(i):
    d=defaultdict(list)
    for row in R:
        k=(row[0],row[2],str(row[3]))
        assert row[4]==len(d[k]),(row[5],row[4],len(d[k]))
        d[k].append(row[i] or '')
    return dict(d)
D['db4']={'sha256':sha(db4),'rows':len(R),
'declared_sha_in_manifest':re.search('DB SHA256:.. ([0-9a-f]{64})',(src/'m30manifest7.md').read_text()).group(1)}
eva=pack(6); mean=pack(10)
for name,i in [('V17',7),('V20',8)]:
    M=pack(i)
    root=D['db4'][name]=summary(M,eva)
    U=subset(M,'f55r')
    root['strict_make']=[[loc(k),n] for k,W in U for n,j,l in starts(W)
         if j==n+2 and l==j+1 and re.search(r'\b(?:make|makes|making)\b',mean[k][n],re.I)]
    root['make_any']=[[loc(k),j+1] for k,W in U for j,w in enumerate(mean[k])
         if re.search(r'\b(?:make|makes|making)\b',w,re.I)]
    groups=[(loc(k),len(W),vec(W))for k,W in subset(M,'f73r')if k[2]=='1']
    V=[w for k,W in subset(M,'f73r')if k[2]=='1' for w in W]
    root['f73r']['line1_by_key']=groups
    root['f73r']['line1_aggregate']=[len(V),vec(V),passes(V)]
    root['f73r']['line1_no_labels']=[len(T:=[r[i] for r in R if r[0]=='f73r' and r[3]==1 and not r[9]]),vec(T),passes(T)]
D['f73r_mapping']={loc(k):next((loc(m) for m,X in subset(ivt('IT2a-n.txt','hold'),'f73r') if m[1]=='@Cc' and X==W),None)
    for k,W in subset(H,'f73r') if k[1].startswith('R')}
D['report_fields']=['id','leaf','paragraph','line_no','one_based_position','token','v17','v20','compiled_v17','gloss_contains_eye','gloss_contains_head']
D['report']=[[r[5],r[0],r[2],r[3],r[4]+1,r[6],r[7],r[8],F(r[6]),bool(re.search(r'\beye\b',r[10] or '',re.I)),bool(re.search(r'\bhead\b',r[10]or'',re.I))]
 for r in R if (r[0]=='f73r' and r[7]in B)or(r[0]=='f55r' and r[7] in A)or r[7]=='q-cera'or(r[0]=='f116r'and r[3]==18 and r[7]=='ch-esa')]
# Independently re-implement score (NOT source execution), with 3 marker inventories parsed as literals.
prog=z2.read('scripts/scan_recipe_templates.py')
func=next(x for x in ast.parse(prog).body if type(x)==ast.FunctionDef and x.name=='score_sharngadhara_paste')
clause=sorted((x for x in ast.walk(func) if type(x)==ast.Compare and isinstance(x.ops[0],ast.In)),key=lambda x:x.lineno)
slots=[set(ast.literal_eval(x.comparators[0]))for x in clause]
assert list(map(len,slots))==[2,6,4]
def match(W):
    pos=[next((i+1 for i,w in enumerate(W) if w in S),0)for S in slots]
    return (sum(bool(u)for u in pos) if pos[0] else 0,pos)
name='SHARNGADHARA_PASTE'
declared=json.loads(z2.read('scripts/recipe_template_matches.json'))[name]
P=defaultdict(list)
for r in R:
    if r[1] in ('RECIPE','BALNEO','PHARMA'):
        P[r[0],r[3],r[1]].append((r[4],r[7] or '',r[10] or ''))
rows={k:[s for _,s,_ in sorted(P[k])] for k in sorted(P)}
k0=('f116r',18,'RECIPE')
W=rows[k0]
score=[(k,match(w)[0],len(w)) for k,w in rows.items()if match(w)[0]]
top=sorted(score,key=lambda x:(-x[1],-x[2]))[:8]
D['template']={'version':'v2-script-v4-data','program_sha':sha(prog),
 'spot_match_forms':W==next(r['forms'] for r in declared if r['folio']=='f116r' and r['line_no']==18),
 'top8_exact_locations_and_scores':[(k[0],k[1],s)for k,s,_ in top]==[(r['folio'],r['line_no'],r['score']) for r in declared],
 'top8_all_forms':all(r['forms']==rows[(r['folio'],r['line_no'],r['section'])] for r in declared),
 'ch_esa_used_by_score':any('ch-esa' in s for s in slots),
 'n':len(W),'score_positions_1based':match(W),
 'removed_ch_esa':match([x for x in W if x!='ch-esa']),
 'reverse':match(W[::-1]),'groups':len(rows),'score_counts':dict(sorted(Counter(match(w)[0] for w in rows.values()).items())),
 'full_score_loci':[[*k,match(w)[1],w.count('ch-esa')] for k,w in rows.items()if match(w)[0]==3],
 'removing_all_ch_esa_changes_score_in':sum(match(w)[0]!=match([s for s in w if s!='ch-esa'])[0]for w in rows.values())}
D['template']['f116r_variants']={}
for fn in D['iv']:
    for m in D['iv'][fn]:
        E=ivt(fn,m)
        words=next(X for k,X in subset(E,'f116r')if k[2]=='18')
        D['template']['f116r_variants'][fn+'-'+m]=match([F(w) if w!='?' else '?' for w in words])
dpd=dp.read('dpd.txt').decode()
D['kena']={}
for i in ['1','2']:
    item=dpd.split('\nkena '+i+',',1)[1].split('\n\n',1)[0]
    D['kena'][i]={x:re.search('  '+x+': (.*)',item).group(1)for x in ('Grammar','ID')}
for f in ['m35pkd4.json','m35pkd4en.json']:
    s=json.loads((src/f).read_text())['pli-tv-kd4:1.1.4']
    D['kena'][f]=' '.join(s.strip('“').split()[:(5 if f=='m35pkd4.json' else 2)])
print(D['db4']['V17']['f73r'])
print(D['f73r_mapping'],D['template'])
print(D['kena'])
Path('audit.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')


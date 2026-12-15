#!/usr/bin/env python3
"""Independent binary-mask implementation for frozen R55. No imported upstream code."""
import argparse, ast, collections, hashlib, itertools, json, math, re, zipfile
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('original',type=Path)
p.add_argument('sources',type=Path)
p.add_argument('--iterations',type=int,default=99999)
a=p.parse_args()
manifest=(a.original/'SHA256SUMS').read_bytes()
assert hashlib.sha256(manifest).hexdigest()=='79b42198fc52592936b7d639ce771f033b494cdac933e2db95359c1294e964cc'
for lin in manifest.decode().splitlines():
    h,n=lin.split()
    assert hashlib.sha256((a.original/n).read_bytes()).hexdigest()==h,n
meta=json.loads((a.original/'sources.json').read_text())
zp=a.sources/'m55c.zip'
assert hashlib.file_digest(zp.open('rb'),'sha256').hexdigest()==meta['optional_zip']['sha256_as_received']
z=zipfile.ZipFile(zp)
pre='Voynich-'+meta['commit']+'/'
b={}
for name,spec in meta['commit_blobs'].items():
    bs=z.read(pre+name)
    assert hashlib.sha256(bs).hexdigest()==spec['sha256'],name
    b[name]=bs.decode('utf8')
prefix='project_hope/session_14/'
struct=json.loads(b['project_hope/vms/vms_structured.json'])
anchors=json.loads(b[prefix+'extended_anchors.json'])['anchors']
chapters=json.loads(b[prefix+'macer_complete.json'])['chapters']
original_saved=json.loads(b[prefix+'macer77_fingerprint.json'])
def literal(name,var):
    tr=ast.parse(b[prefix+name])
    return next(ast.literal_eval(x.value) for x in tr.body if isinstance(x,ast.Assign) and any(isinstance(q,ast.Name) and q.id==var for q in x.targets))
lex=literal('parse_full_macer.py','PHARMA_SUBSTANCES')
def words(s):
    return re.findall(r'[a-z]+',s.casefold())
def extract(c):
    return {lex[w] for w in words(c['text']) if w in lex and not lex[w].startswith('Q_')}
assert all(extract(c)==set(c['ingredients']) for c in chapters)
keys={c['name'].casefold():i for i,c in enumerate(chapters)}
F=[]
missing=collections.Counter()
for rec in anchors:
    found=None
    parts=[t for t in re.split(r'[/,\s]',((rec.get('species') or '')+' '+(rec.get('common') or '')).casefold()) if len(t)>=4]
    for nm,idx in keys.items():
        if any(q in nm or nm in q for q in parts):
            found=idx
            break
    if found is None: missing['no-name']+=1
    elif len(chapters[found]['ingredients'])<2: missing['less-than-two']+=1
    else: F.append((rec['folio'],found))
policy=set('o l d r v x k m f t y c s sh p ch air h'.split())
def flatten(f):
    return [x for b0 in f.get('blocks',[]) for ln in b0['lines'] for x in ln['words']]
glob=collections.Counter()
pw={}
for f,pag in struct['folios'].items():
    pw[f]=set()
    for w in flatten(pag):
        stem=(w.get('morphology') or {}).get('root') or ''
        if len(stem)<2:continue
        glob[stem]+=1
        if w['eva_primary'] not in policy:pw[f].add(stem)
R=[{k for k in pw[f] if glob[k]>=3} for f,_ in F]
I=[extract(chapters[i]) for f,i in F]
def compress(rows):
    h=collections.defaultdict(int)
    for i,st in enumerate(rows):
        for k in st:h[k]|=1<<i
    return {k:v for k,v in h.items() if v.bit_count()>=2}
def bypattern(data):
    q=collections.defaultdict(list)
    for k,v in data.items():q[v].append(k)
    return {p:sorted(v) for p,v in q.items()}
def distinct(R,I):
    return [(R[m][0],I[m][0],[F[i][0] for i in range(len(F)) if m>>i&1])
            for m in sorted(R.keys()&I.keys()) if len(R[m])==len(I[m])==1]
def indices(st):
    return [i for i in range(st.bit_length()) if st>>i&1]
rm=bypattern(compress(R)); im=bypattern(compress(I))
root_one={k for k,v in rm.items() if len(v)==1}
ing_one={k for k,v in im.items() if len(v)==1}
unique=distinct(rm,im)
frozen=json.loads((a.original/'results.json').read_bytes())
assert unique==[(m['root'],m['ingredient'],m['folios']) for m in original_saved['unique_matches']]
assert [[x['folio'],x['chosen']] for x in frozen['fp']['retained_rows']]==[[f,i+1] for f,i in F]
n=len(F)
freq=collections.Counter(i for f,i in F)
unique_places=[k for k,(f,i) in enumerate(F) if freq[i]==1]
fixed=[(F[k][0],F[k][1]+1) for k in range(n) if k not in unique_places]
def ptest(single_only):
    import random
    rng=random.Random(551215)
    count=collections.Counter()
    ids=[indices(v) for v in ing_one]
    for t in range(a.iterations):
        avail=unique_places.copy() if single_only else list(range(n))
        src=avail.copy(); rng.shuffle(src)
        order=list(range(n))
        for x,y in zip(avail,src):
            order[x]=y
        num=sum(sum(1<<order[i] for i in s) in root_one for s in ids)
        count[num]+=1
    ge=sum(k for v,k in count.items() if v>=len(unique))
    return {'dist':dict(sorted(count.items())), 'ge':ge,'B':a.iterations,'plus_one':(1+ge)/(1+a.iterations)}
per=ptest(False)
if a.iterations==99999:
    assert per['dist']=={int(k):v for k,v in frozen['fp']['strict']['permutation']['dist'].items()}
cnt_r=collections.Counter(p.bit_count() for p in root_one)
cnt_i=collections.Counter(p.bit_count() for p in ing_one)
expect=sum(cnt_r[k]*cnt_i[k]/math.comb(n,k) for k in cnt_i)
selected_p=1/math.comb(n,2)
assert sum(cnt_i.values())<=len(compress(I))
I1=[st-{'I_piper'} if f=='f48v' else st for (f,i),st in zip(F,I)]
assert [F[k][0] for k,st in enumerate(I1) if 'I_piper' in st]==['f28r']
I2=[st for (f,i),st in zip(F,I) if f not in {'f48v','f28r'}]
R2=[st for (f,i),st in zip(F,R) if f not in {'f48v','f28r'}]
checks={
    'sources':{'author_data_meta':struct['_meta']['source_primary'],'chapter_ingredients_rebuilt':len(chapters),
               'candidate_initial_rows':len(anchors),'exclusion':dict(missing)},
    'inventory':{'chapter_rows':[[f,i+1] for f,i in F],'distinct_chapters':len(freq),'number_of_distinct_folios':len({f for f,i in F}),
                 'eligible_root_columns':len(compress(R)), 'eligible_lat_columns':len(compress(I)), 'eligible_column_names':sorted(compress(I)),
                 'exact':[(rm[k],im[k],indices(k)) for k in sorted(rm.keys()&im.keys())],
                 'unique':unique,'cht_global_tokens':glob['cht']},
    'null':{'seed':551215,'root_rare_pattern_count':dict(sorted(cnt_r.items())), 'latin_rare_pattern_count':dict(sorted(cnt_i.items())),
            'conditional_expectation':expect,'selected_two_face_only':selected_p,'exchange_all':per,
            'sensitivity_hold_repeated_chapters_fixed':{'singleton_rows':len(unique_places),'fixed_rows':fixed,
               'test':ptest(True)}},
    'sensitivity':{'change_one_Latin_piper_cell_f48v':{'piper_left_raw':['f28r'],'piper_column_eligible':'I_piper' in compress(I1),
                 'remaining_unique':distinct(rm,bypattern(compress(I1)))},
               'leave_out_both_discovery_pages':{'n':len(R2),'cht_other_rows':sum('cht' in s for s in R2),
                   'piper_other_rows':sum('I_piper' in s for s in I2)}}
}
print(json.dumps(checks,ensure_ascii=False,indent=2))

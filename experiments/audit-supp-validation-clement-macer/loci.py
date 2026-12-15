#!/usr/bin/env python3
"""Second tokenization and RF projection sensitivity on the four cited author lines."""
import argparse, ast, hashlib, json, re, zipfile
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('original',type=Path)
p.add_argument('sources',type=Path)
p.add_argument('rf_er',type=Path)
a=p.parse_args()
meta=json.loads((a.original/'sources.json').read_bytes())
z=zipfile.ZipFile(a.sources/'m55c.zip')
pref='Voynich-'+meta['commit']+'/'
def read(n):
    data=z.read(pref+n)
    assert hashlib.sha256(data).hexdigest()==meta['commit_blobs'][n]['sha256']
    return data.decode()
source=read('README.md')
text=json.loads(read('project_hope/session_14/macer_complete.json'))['chapters']
lex_source=read('project_hope/session_14/parse_full_macer.py')
node=next(i.value for i in ast.parse(lex_source).body if isinstance(i,ast.Assign) and any(isinstance(j,ast.Name) and j.id=='PHARMA_SUBSTANCES' for j in i.targets))
lex=ast.literal_eval(node)
ref=[l.removeprefix('EVA:').split() for l in source.splitlines() if l.startswith('EVA:')]
quote=[re.search(r'\*"([^"]+)"\*',l)[1] for l in source.splitlines() if 'Macer' in l and '*"' in l]
spots=[('f48v.10',[(7,'piper'),(10,'acetum')],7),
       ('f48v.8',[(2,'oleum'),(7,'sal')],7),
       ('f9v.2',[(3,'oleum'),(4,'acetum')],40),
       ('f28r.4',[(2,'piper'),(5,'acetum')],41)]
def bword(l, separ=False):
     l=l.replace('<->','.').replace('<~>','.')
     l=re.sub(r'<[^>]*>','',l)
     l=re.sub(r'\[([^]:]+):[^]]+\]',r'\1',l)
     l=l.translate(str.maketrans('','','!\u0027{}'))
     l=l.replace(',', '.' if separ else '')
     return re.findall(r'[^.\s]+',l)
r=[('ZL',a.sources/'m47fixzl.txt'),('IT',a.sources/'IT2a-n.txt'),('RF-e',a.sources/'RF1b-e.txt'),
   ('VT',a.sources/'VT0e-n.txt'),('RF-er',a.rf_er)]
res={}
for who,f in r:
    b=f.read_bytes()
    h=meta['other'][f.name]['sha256'] if who!='RF-er' else 'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'
    assert hashlib.sha256(b).hexdigest()==h
    out={}
    for (loc,ix,cn),ref_line in zip(spots,ref):
        x,=[i.split('>',1)[1] for i in b.decode('latin1').splitlines() if i.startswith('<'+loc+',')]
        first,second=(ref_line[i-1] for i,g in ix)
        w=bword(x)
        out[loc]={'exact_line': w==ref_line,'exact_split_comma':bword(x,True)==ref_line,
            'ordered_pairs':[(i+1,j+1) for i,q in enumerate(w) for j,k in enumerate(w) if i<j and q==first and k==second]}
    res[who]=out
def norm(s,loose=False):
    s=s.casefold()
    if loose:s=s.replace('j','i').replace('v','u')
    return re.findall('[a-z]+',s)
def scan(s,q,case):
    w=norm(s,case)
    steps=[norm(piece,case) for piece in q.split('...')]
    start=0
    for D in steps:
        opts=[n for n in range(start,len(w)-len(D)+1) if w[n:n+len(D)]==D]
        if not opts:return False
        start=opts[0]+len(D)
    return True
tails={}
for (loc,ix,cn),q in zip(spots,quote):
    labels=['I_'+g for i,g in ix]
    s=text[cn-1]['text']
    segs=[norm(t) for t in re.split(r'[;.!?]+',s)]
    hits={label:[(i,j,w) for i,part in enumerate(segs,1) for j,w in enumerate(part,1) if lex.get(w)==label] for label in labels}
    tails[loc]={'native_exact_source_chapters':[i+1 for i,c in enumerate(text) if scan(c['text'],q,False)],
       'i_j_u_v_normalized_source_chapters':[i+1 for i,c in enumerate(text) if scan(c['text'],q,True)],
       'chapter_ingredient_lexeme_positions':hits,
       'same_section_forward_gap_max10':[ (q0,k0,k1) for q0,k0,_ in hits[labels[0]] for q1,k1,_ in hits[labels[1]] if q0==q1 and 0<k1-k0<=11]}
o=json.load((a.original/'results.json').open())
for k,alias in [('ZL','ZL'),('IT','IT'),('RF','RF-e'),('VT','VT')]:
 for loc,*_ in spots:
    assert res[alias][loc]['exact_line']==o['rows'][loc]['editions'][k]['line']
    assert res[alias][loc]['ordered_pairs']==[tuple(x) for x in o['rows'][loc]['editions'][k]['pair']]
for loc,*_ in spots:
    assert tails[loc]['native_exact_source_chapters']==o['rows'][loc]['Macer']['ordered_quotes']
    assert tails[loc]['same_section_forward_gap_max10']==[tuple(x) for x in o['rows'][loc]['Macer']['strict']['current']['same_10_forward']]
print(json.dumps({'manuscript_token_comparison':res,'Macer_claim_check':tails},indent=2))

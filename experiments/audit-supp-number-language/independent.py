#!/usr/bin/env python3
"""Independent read-only audit of Round36. Archive code is read as data, not run."""
import csv
import hashlib
import itertools
import json
import re
import runpy
import sqlite3
import sys
import unicodedata as U
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

R, D = map(Path,sys.argv[1:3])
H = lambda b: hashlib.sha256(b).hexdigest()
assert H((R/'SHA256SUMS').read_bytes()) == '3da6fab2ad092c278e0eda1e2634fbd5d48096d95bfd50e6dcaabe7741fe5a34'
checks = {}
for line in (R/'SHA256SUMS').read_text().splitlines():
    h, f = line.split()
    assert H((R/f).read_bytes()) == h, f
    checks[f] = h
S = {}
for line in (R/'sources.txt').read_text().splitlines():
    kind, f, h, url = line.split()
    assert H((D/f).read_bytes()) == h, f
    S[f] = h
with ZipFile(D/'m30kb2.zip') as z:
    H_LINES=z.read('data/voynich_eva_transcription.txt').decode('latin-1').splitlines()
    Z2_SQL=z.read('translation/voynich_v17_corpus.db')
    db_script=z.read('scripts/build_database.py').decode().splitlines()
    hl_script=z.read('scripts/h12_decoder.py').decode().splitlines()
    assert 'silent' in hl_script[75] and '/ph/' in hl_script[80]
    # The audit's packaged decoder is reused ONLY for outputs under hypothetical boundary
    # and spelling variants. Direct counts and null expectations below use archived DB fields.
    decoder=runpy.run_path(str(R/'key.py'))['key'](z)
with ZipFile(D/'m30kb4.zip') as z:
    Z4_SQL=z.read('translation/voynich_v20_corpus.db')
assert '9de4c703' in (D/'m30manifest7.md').read_text()
D7_SHA=re.search(r'DB SHA256:\*\* ([0-9a-f]{64})',(D/'m30manifest7.md').read_text())[1]
term=('pha','pada','makha')
expected_form={'cphy':'pha','opydy':'pada','otydy':'tada','chpdy':'pada',
               'shckhy':'makha','qokdshckhy':'q-kadamakha','cphyykchhdy':'phaagada'}
for a,b in expected_form.items():
    assert decoder(a)==b,(a,decoder(a),b)

def grouped(bs):
    con=sqlite3.connect(':memory:')
    con.deserialize(bs)
    con.execute('PRAGMA trusted_schema=OFF')
    con.execute('PRAGMA query_only=ON')
    cols={r[1] for r in con.execute('PRAGMA table_info(tokens)')}
    later = 'decoded_v20' in cols
    assert 'decoded_v17' in cols and 'meaning_fixed' in cols
    fs= ['folio','paragraph','line_no','position','eva','section','decoded_v17','meaning_fixed','token_id']
    if later:fs.append('decoded_v20')
    rows=defaultdict(list)
    for d in con.execute('SELECT '+','.join(fs)+' FROM tokens ORDER BY folio, paragraph, line_no, position'):
        f,p,n,i,*_=d
        assert len(rows[f,p,n])==i,(f,p,n,i)
        rows[f,p,n].append(dict(zip(fs,d)))
    con.close()
    return rows,later

Z2,has2=grouped(Z2_SQL)
Z4,has4=grouped(Z4_SQL)
assert not has2 and has4 and set(Z2)==set(Z4)
E4={k:[d['eva'] for d in v] for k,v in Z4.items()}
F4={k:[d['decoded_v17'] for d in v] for k,v in Z4.items()}
assert all([d['eva'] for d in Z2[k]]==E4[k] for k in Z4)
pairs=[(k,i+1,i+2) for k,words in F4.items() for i in range(len(words)-1) if words[i:i+2]==['pada','pha']]
assert pairs==[(('f20v','P',1),9,10)]
v2v4_different = sum(a['decoded_v17']!=b['decoded_v17'] for k in Z4 for a,b in zip(Z2[k],Z4[k]))

def stats(rows, db=False, section=False):
    out = {}
    for name, pred in [('all',lambda k:True),('ASTRO',lambda k: 'f57'<=k[0]<'f59' or 'f65'<=k[0]<'f67'),
                       ('f65v',lambda k:k[0]=='f65v')]:
        chosen={k:v for k,v in rows.items() if pred(k)}
        if db and name=='ASTRO':
            assert set(chosen)=={k for k,v in Z4.items() if v[0]['section']=='ASTRO'}
        C=Counter(w for words in chosen.values() for w in words)
        match=Counter()
        coa=[]
        for k,words in chosen.items():
            match.update((a,b) for a,b in zip(words,words[1:]) if a in term and b in term)
            if 'pada' in words and 'pha' in words:
                coa.append(['.'.join((k[0],k[1],str(k[2]))),[i+1 for i,w in enumerate(words) if w=='pada'],[i+1 for i,w in enumerate(words) if w=='pha']])
        out[name]={'lines':len(chosen),'slots':sum(C.values()), 'forms':{t:C[t] for t in term},
           'forward':match['pha','pada'],'reverse':match['pada','pha'],
           'cooccurrence':coa,'with_all_three':sum(set(term)<=set(w) for w in chosen.values())}
    return out

raw={}
excluded_loci=[]
for l in H_LINES:
    if ';H>' not in l or not l.startswith('<f'): continue
    k,_,d=l[1:].partition(';H>')
    f,p,i=k.split('.')
    if not re.fullmatch(r'[A-Za-z]+[0-9]*',p) or not i.isdecimal():
        excluded_loci.append(k)
        continue
    assert (f,p,int(i)) not in raw
    raw[f,p,int(i)]=d.strip()
def own_parse(t,mode):
    if mode=='plant_to_period':
        t=t.replace('-{plant}','.')
    t=re.sub(r'\{[^}]*\}','',t)
    if mode=='book':
        t=t.translate(str.maketrans('-=', '  ', '*!?'))
        words=[q.strip() for q in t.split('.')]
        return [w for w in words if re.fullmatch(r'[a-z]+',w)]
    t=re.sub(r'<.*?>|@\d+;','',t)
    return [q for q in ''.join(c.lower() for c in t if c in '.ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz').split('.') if q]
variants={}
hypE={}
for m in ['db_join','plant_to_period','book']:
    ed={k:ws for k,t in raw.items() if (ws:=own_parse(t,m))}
    hypE[m]=ed
    variants[m]=stats({k:[decoder(w) for w in words] for k,words in ed.items()})
assert hypE['db_join']==E4
changed=sum(hypE['db_join'].get(k)!=hypE['plant_to_period'].get(k) for k in raw)
affected={}
for n in range(1,7):
    k=('f65v','P',n)
    affected[str(n)]={m:hypE[m][k] for m in hypE}
    affected[str(n)]['raw_H']=raw[k]
    affected[str(n)]['DB4_V17']=F4[k]
assert [variants[x]['ASTRO']['slots'] for x in variants]==[1421,1432,1409]
assert [list(variants[x]['ASTRO']['forms'].values()) for x in variants]==[[1,2,2],[2,2,3],[1,2,2]]

# Direct code-independent null enumeration for the old V17 positions:
# enumerate the productive path count using neighboring p slots, not permuted words.
slot_test={}
all_combs=ge_reverse=ge_either=0
for k, W in F4.items():
    if not {'pada','pha'} <= set(W):
        continue
    possible=[i for i,w in enumerate(E4[k],1) if 'p' in w]
    assert W.count('pada')==W.count('pha')==1 and W.index('pada')+1 in possible and W.index('pha')+1 in possible
    order=[(a,b) for a in possible for b in possible if a!=b]   # pada, pha
    slot_test[k]=order
for case in itertools.product(*slot_test.values()):
    all_combs +=1
    ge_reverse += any((b-a)==1 for a,b in case)
    ge_either += any(abs(b-a)==1 for a,b in case)
f_rev=Fraction(ge_reverse,all_combs)
f_any=Fraction(ge_either,all_combs)
assert (ge_reverse, ge_either, all_combs)==(2328,4368,10080)
S2=defaultdict(lambda:[0,0,0,0]); observations=0
for k, words in F4.items():
    c=S2[(Z4[k][0]['section'],k[-1]==1)]
    b=sum('p' in w for w in E4[k])
    n1,n2=words.count('pha'),words.count('pada')
    c[0]+=n1
    c[1]+=n2
    c[2]+=b
    c[3]+=b*(b-1)
    observations+=n1*n2
expect=sum(Fraction(a*b*r,n*(n-1)) for a,b,n,r in S2.values() if n>1)
as_t={k:list(L) for k,L in F4.items()}
as_t[('f20v','P',1)][8]=decoder('otydy')
tchange=stats(as_t)
as_hard={k:list(L) for k,L in F4.items()}
as_hard[('f20v','P',1)][8]='?'
unread=stats(as_hard)
assert f_rev==Fraction(97,420) and f_any==Fraction(13,30)
assert tchange['all']['reverse']==unread['all']['reverse']==0

L={}
for v in ['ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt','RF1b-e.txt']:
    files=(D/v).read_text(encoding='latin-1').splitlines()
    L[v]={n:next(l.split('>',1)[1].strip() for l in files if l.startswith('<'+n+',')) for n in ('f20v.1','f65v.6')}
    assert L[v]['f20v.1'].endswith('.opydy.cphy')

def edlines(name):
    with ZipFile(D/name) as z:
        root=ET.fromstring(z.read('content.xml'))
    out={}
    P=[]
    for p in root.iter():
        if p.tag.rsplit('}',1)[-1]!='p': continue
        s=U.normalize('NFC',''.join(p.itertext()).strip())
        P.append(s)
        m=re.match(r'\[line (\d+)\]\s*(.*)',s)
        if m:out[int(m[1])]=m[2]
    return out,P
SIN,SinP=edlines('m36z3824419.odt')
TAM,TamP=edlines('m36z3824468.odt')
EAR,EarlyP=edlines('m36z3592361.odt')
assert 'piḷima-pasakin' in SIN[3]
assert 'biju-vaṭa-yāḷak' in SIN[12]
assert all(q in SIN[13] for q in ['biju-[sa]-yāḷak','biju-pass-yāḷak','biju-doḷos-yāḷak'])
assert 'oru yāḷatt' in TAM[3] and 'āṟu yāḷatt' in TAM[4] and 'añju yāḷatt' in TAM[4] and 'ṉṉiraṇḍu yālatt' in TAM[5]
assert 'pas-havuruddekā' in EAR[1] and 'pas tulābhārayak' in EAR[2]
relevant_note = [p for p in SinP if p.startswith('[Ll. 12–24]')]
assert len(relevant_note)==1
snip=relevant_note[0].split('New Badalagoḍa',1)[1].split('Gonāṇika',1)[0]
assert all(w in snip for w in ('five','Old Badalagoḍa')) and 'twelve' not in snip
# The full printed paragraph DOES include later twelve amuṇas; the first/subtotal 12 yāḷas is omitted.
assert any('twelve' in p and 'amu' in p for p in SinP if p.startswith('[Ll. 12–24]'))
db2stats=stats({k:[d['decoded_v17'] for d in v]for k,v in Z2.items()},db=True)
db4stats=stats(F4,db=True)
db20stats=stats({k:[d['decoded_v20'] for d in v]for k,v in Z4.items()},db=True)
gloss=[[d['token_id'],d['eva'],d['decoded_v17']] for k,v in Z4.items() for d in v
       if d['section']=='ASTRO'and re.search(r'\bfive\b',d['meaning_fixed'] or '',re.I)]
assert gloss==[[10275,'cphy','pha'],[10311,'cphyykchhdy','phaagada']]
out={
 'frozen_checksum':H((R/'SHA256SUMS').read_bytes()),'pack_members':len(checks),'source_members':len(S),
 'dB_SHA256':{'V2_internal':H(Z2_SQL),'V4_internal':H(Z4_SQL),'V7_manifest_not_tested':D7_SHA},
 'old_DBs_same_EVA_positions':sum(map(len,E4.values())),
 'V2_V4_decoded_v17_differences_all':v2v4_different,
 'DB2_V17':db2stats,'DB4_V17':db4stats,'DB4_V20':db20stats,
 'preprocessing_counterfactuals':variants,'changed_lines':changed,'H_non_numeric_excluded_loci':excluded_loci,'f65v_rows':affected,
 'ASTRO_gloss_five':gloss,'candidate_output_spelling_check':expected_form,'IVT_actual_rows':L,
 'when_f20v_old_p_is_t':tchange['all'],'when_f20v_old_p_is_unclear':unread['all'],
 'conditional_null':{'exact_cases':all_combs,'at_least_one_reverse_cases':ge_reverse,'either_cases':ge_either,
                     'p_reverse':str(f_rev),'p_either':str(f_any),'stratified_expectation':float(expect),'observed_pairs':observations},
 'epigraphy':{'Sinhala1_terms':['biju-vaṭa-yāḷak','biju-[sa]-yāḷak','biju-pass-yāḷak','biju-doḷos-yāḷak'],
            'Tamil3to5_terms':['oru','āṟu','añju','paṉṉiraṇḍu'],
            'Sinhala3_noun_before_numeral':'piḷima-pasakin','earlier_pre_nominal':['pas-havuruddekā','pas tulābhārayak'],
            'expected_total_in_partial_register':12,'restored_six_not_photographic':True}
}
print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))

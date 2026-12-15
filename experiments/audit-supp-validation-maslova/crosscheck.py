"""Independent address, lexical-bound and class-label audit of public HTML + IVTFF.
Reads data only, no remote/external code and no proposed medical or language content.
"""
import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
import hashlib
import html
import json
from pathlib import Path
import re
import string

a=argparse.ArgumentParser()
for k in ('frozen','corpus','raw','yale'):
    a.add_argument(k,type=Path)
args=a.parse_args()
P=args.frozen
H=lambda x:hashlib.sha256(x).hexdigest()
assert H((P/'SHA256SUMS').read_bytes())=='a65afd44ca9859bf05ac11e8fade0be970e533fd80a33eaacf678023ccb9ee8c'
for ln in (P/'SHA256SUMS').read_text().splitlines():
    v,f=ln.split('  ',1)
    assert H((P/f).read_bytes())==v,f
inputs={}
with (P/'sources.tsv').open() as f:
    for row in csv.DictReader(f,delimiter='\t'):
        if row['sha256']=='-':continue
        k=row['group']; nm=row['path']
        file=(args.corpus if k=='corpus' else args.yale if k=='yale' else args.raw)/nm
        aliases={'f1r.jpg':'1006076.jpg','f75r.jpg':'1006208.jpg'}
        if k=='yale' and not file.exists():
            file=args.yale/aliases[nm]
        h=H(file.read_bytes())
        assert h==row['sha256'],(nm,h)
        inputs[nm]=h
assert len(inputs)==11
s=" ".join(html.unescape((args.raw/'claim.html').read_text()).split())
# Use the section headers in the full public rendering, not the search excerpt.
p45=s.split('4.5 Reverse Cipher Test',1)[1].split('4.6 Cluster Analysis',1)[0]
def locate(left,right):
    z=p45.split(left,1)[1].split(right,1)[0].strip().split()
    assert all(re.fullmatch('[a-z]+',i) for i in z)
    return tuple(z)
a_gen=locate('Generated text:','Real Voynich A text')
a_cited=locate('Real Voynich A text (f1r, line 1):','The generated text shares')
b_gen=locate('Generated text (B):','Real Voynich B text')
b_cited=locate('Real Voynich B text (f75r, line 1):','The generated text reproduces')
mathblock=s.split('4.1.4 Coverage',1)[1].split('4.2 Contextual Consistency Tests',1)[0]
m=re.search(r'Value\s+~([\d,]+)\s+(\d+)\s+~([\d,]+)\s+(\d+)\s+~(\d+)%',mathblock)
assert m
unique,named,total,mapped,claimed=(int(v.replace(',','')) for v in m.groups())
assert (unique,named,total,mapped,claimed)==(9000,14,37000,391,40)
assert 'These 22 tokens account for approximately 40%' in s.split('3.3 Stage I:',1)[1].split('3.4 Stage II:',1)[0]
assert 'These 14 tokens cover ~40%' in s.split('3.8 Limitations',1)[1].split('4. Results',1)[0]

lex=set('chol chor shol cthol shor daiin sho or koeam chedy shedy qokeedy qokedy aror'.split())
assert len(lex)==14
markers={
'A':set('chol chor shol cthol sho shor'.split()),
'B':set('chedy shedy qokeedy qokedy cheol'.split())}
train={'f1r','f75r','f103r'}
hold=[f'f{x}{s}' for x in (24,80,105) for s in 'rv']
paths={'ZL':'ZL3b-n.txt','IT':'structure/IT2a-n.txt','VT':'structure/VT0e-n.txt','RF':'structure/RF1b-e.txt'}

def match(left,right):
    # Hunt-Szymanski LCS: traverse matching right indices in descending order
    # within each input word, then longest strictly increasing subsequence.
    ix=defaultdict(list)
    for j,k in enumerate(right):
        if k is not None:ix[k].append(j)
    tail=[]
    for k in left:
        if k is None:continue
        for j in reversed(ix[k]):
            q=bisect_left(tail,j)
            if q<len(tail):tail[q]=j
            else:tail.append(j)
    return {'lengths':[len(left),len(right)],
            'same_1based':[j for j,(x,y) in enumerate(zip(left,right),1) if x==y and x is not None],
            'multiset_overlap':sum((Counter(x for x in left if x is not None)&Counter(x for x in right if x is not None)).values()),
            'lcs':len(tail)}
assert match(['x','x','a'],['a','x','x'])['lcs']==2
assert match([None],[None])['lcs']==0

def parse(path):
    meta={};rows=[];bad=[]
    for raw in path.read_bytes().decode('latin-1').splitlines():
        if not raw.startswith('<'):continue
        m,close,rest=raw.partition('>')
        assert close,(path,raw[:70])
        x=m[1:].split('.',1)
        if len(x)==1:
            face=x[0]
            assert re.fullmatch(r'f(?:\d+[rv]\d*|Ros)',face)
            labels=dict(re.findall(r'\$(\w)=([^\s>]+)',rest))
            meta[face]=(labels.get('L'),labels.get('H'),labels.get('I'))
        else:
            face=x[0]
            addr,sep,kind=x[1].partition(',')
            if not(addr.isdecimal() and sep and len(kind)==3):
                bad.append(m)
                continue
            assert face in meta,(face,addr)
            # Structural interruption stays a separate chunk for exact addresses.
            bits=re.split('<->|<~>',rest)
            # Other <...> syntax is editorial (no literal readable characters).
            bits=[re.sub('<[^>]+>','',b)for b in bits]
            rows.append((face,int(addr),kind,bits))
    assert not bad,(path,bad[:8])
    return meta,rows

def cells(pieces,split):
    for q in pieces:
        b=q
        if split:b=b.replace(',','.')
        for w in b.strip().split('.'):
            w=w.strip()
            if w:yield w if all(c in string.ascii_lowercase for c in w) else None

def summary(rows,meta,split,p0):
    cc=Counter();facecount=defaultdict(Counter);rows_with_data=set()
    for face,i,kind,pieces in rows:
        if p0 and kind[1:]!='P0':continue
        ts=list(cells(pieces,split))
        cc.update(ts)
        if ts:rows_with_data.add(face)
        facecount[face].update(t for t in ts if t is not None)
    opa=cc.pop(None,0)
    n=sum(cc.values()); alln=n+opa
    best=sorted(cc.values(),reverse=True)
    other=sorted([cnt for w,cnt in cc.items() if w not in lex],reverse=True)
    fixed=sum(cc[w]for w in lex)
    additional=sum(other[:8]); free22=sum(best[:22])
    assert len(best)>=22 and fixed+additional<=free22<=n
    counts_class=Counter();counts_hand=Counter();known_no_readable=[]
    holdout={}
    for name in sorted(rows_with_data):
        cnt=facecount[name]
        if name in train:continue
        L,Hd,I=meta[name]
        ca=sum(cnt[w]for w in markers['A'])
        cb=sum(cnt[w]for w in markers['B'])
        pred='A' if ca>2*cb else 'B' if cb>2*ca else 'MIXED'
        if name in hold:holdout[name]={'currier_label':L,'hand':Hd,'pred':pred,'strict_marker_A_B':[ca,cb]}
        if L not in ('A','B'):continue
        if not cnt:
            known_no_readable.append(name);continue
        counts_class[L,pred]+=1
        counts_hand[L,Hd]+=1
    # Partitioned repeat conditions are not asserted as linguistic independent samples.
    repeat={}
    for k in ('panel_including_Rosette_if_requested','numeric_leaf_non_Rosette'):
        # Threshold computation uses every originally assigned face, including
        # publication examples; holdout exclusion is only for classifiers.
        T=defaultdict(set)
        for f,cnt in facecount.items():
            l=meta[f][0]
            if l not in ('A','B'):continue
            if k.startswith('numeric') and f=='fRos': continue
            src=re.match(r'f\d+',f)[0] if k.startswith('numeric') else f
            for w in cnt:T[l,w].add(src)
        q={l:{w for (L,w),F in T.items() if L==l and len(F)>=3}for l in ('A','B')}
        repeat[k]={'any':len(q['A']|q['B']),'both':len(q['A']&q['B']), 'named_14':len(lex&(q['A']|q['B']))}
    named_by_group={w:{l:sum(c[w] for f,c in facecount.items() if meta[f][0]==l) for l in ('A','B')} for w in sorted(lex)}
    return {
      'named_forms_by_existing_currier_label':named_by_group,
      'readable':n,'opaque':opa,'total':alln,'named14':fixed,
      'named14_all_opaque_assigned_bound':(fixed+opa)/alln,
      'named14_plus8_max_hits_readable':fixed+additional,
      'free22_max_hits_readable':free22,
      'named14_plus8_all_opaque_assigned_bound':(fixed+additional+opa)/alln,
      'free22_all_opaque_assigned_bound':(free22+opa)/alln,
      'classifier_n_known_after_example_faces_removed':sum(counts_class.values()),
      'classifier_n_assignable':sum(k for (l,p),k in counts_class.items()if p!='MIXED'),
      'classifier_n_correct':sum(k for (l,p),k in counts_class.items()if l==p),
      'majority_fixed':max((sum(k for (l,p),k in counts_class.items() if l==L) for L in ('A','B')),default=0),
      'known_but_all_opaque':sorted(known_no_readable),
      'holdout':holdout,
      'classifier_confusion':{f'{l}:{p}':k for (l,p),k in counts_class.items()},
      'assigned_A_B_by_hand':{f'{l}:{p}':k for (l,p),k in counts_hand.items()},
      'repeat':repeat,
    }

frozen=json.loads((P/'results.json').read_text())
frozen_bounds=json.loads((P/'sensitivity.json').read_text())
C={}
for ed,rel in paths.items():
    M,all_rows=parse(args.corpus/rel)
    kept=[r for r in all_rows if r[0]!='fRos']; ros=[r for r in all_rows if r[0]=='fRos']
    assert len(ros)==(160 if ed in ('RF','ZL') else 0)
    E={'lookup':{},'numeric_only':{},'including_fRos_if_present':{}, 'fRos_extra_rows':len(ros),
       'fRos_existing_labels':M.get('fRos')}
    for split,mode in ((False,'dots_with_opaque_comma'), (True,'explicit_comma_split')):
        firsts={}
        for f,num,kind,p in kept:
            if (f,num) in (('f1r',1),('f1r',16),('f75r',1)):
                assert (f,num) not in firsts
                firsts[f,num]=(kind,p)
        locations=[]
        for f,num,k,p in kept:
            if f=='f1r' and any(tuple(cells([z],split))==a_cited for z in p):locations.append(num)
        text=lambda f,n:tuple(cells(firsts[f,n][1],split))
        E['lookup'][mode]={
            'a_cited_against_f1r_dot1':match(a_cited,text('f1r',1)),
            'a_cited_against_f1r_dot16':match(a_cited,text('f1r',16)),
            'exact_A_cited_line_ids_on_f1r':locations,
            'b_cited_against_f75r_dot1':match(b_cited,text('f75r',1)),
            'b_generated_against_f75r_dot1':match(b_gen,text('f75r',1)),
            'explicit_segments_in_transcription_f75r_dot1':len(firsts['f75r',1][1])}
        for base,label in ((kept,'numeric_only'),(all_rows,'including_fRos_if_present')):
            E[label][mode]={}
            for p0,roles in ((False,'all_roles'),(True,'P0_only')):
                q=summary(base,M,split,p0)
                if label=='numeric_only':
                    r=frozen['editions'][ed][mode][roles]
                    g=r['classifiers']['listed_marker_names']
                    b=frozen_bounds[ed][mode][roles]
                    assert (q['readable'],q['opaque'],q['named14'])==(r['readable'],r['unreadable'],r['named_14_occurrences'])
                    assert (q['classifier_n_known_after_example_faces_removed'],q['classifier_n_assignable'],q['classifier_n_correct'])==(g['known_currier_after_source_faces_removed'],g['assigned_A_or_B'],g['classified_in_agreement'])
                    assert q['named14_plus8_max_hits_readable']==b['max_22_if_includes_named_14'] and q['free22_max_hits_readable']==b['max_22_unconstrained']
                    t=q['repeat']
                    assert t['panel_including_Rosette_if_requested']['any']==r['threshold_types']['face']['unique_either'] and t['numeric_leaf_non_Rosette']['any']==r['threshold_types']['leaf']['unique_either']
                E[label][mode][roles]=q
    C[ed]=E
def maxima(key,allow_p0):
    out=[]
    for k,x in C.items():
        for mode,p in x[key].items():
            for role,q in p.items():
                if role=='P0_only' and not allow_p0:continue
                out.append((q['named14_plus8_all_opaque_assigned_bound'],q['free22_all_opaque_assigned_bound'],k,mode,role))
    p=max(out,key=lambda x:x[0]); u=max(out,key=lambda x:x[1]); cols=('edition','boundary','roles')
    return {'fixed14_plus8': {'bound':p[0],**dict(zip(cols,p[2:]))},'free22': {'bound':u[1],**dict(zip(cols,u[2:]))}}
ret={'archived_hashes':inputs, 'published_comparisons':{
    'A_generated_vs_A_cited':match(a_gen,a_cited),'B_generated_vs_B_cited':match(b_gen,b_cited),
    'B_generated_exact_hedged_alternation_words_present':sorted(set(b_gen)&{'chedy','shedy','qokeedy'}),
    'B_cited_exact_alternation_words_present':sorted(set(b_cited)&{'chedy','shedy','qokeedy'}),
    'table_4_1_4':{'named_types':named,'approx_total':total,'mapped_occurrences':mapped,'approx_claimed_pct':claimed,
    'arithmetic_pct':100*mapped/total,'actual_n_needed_at_40_pct_of_printed_total':round(total*claimed/100)}},
    'edition_checks':C, 'maxima':{k:{'all_roles_only':maxima(k,False),'including_P0':maxima(k,True)}for k in ('numeric_only','including_fRos_if_present')}}
print(json.dumps(ret,indent=2,sort_keys=True))

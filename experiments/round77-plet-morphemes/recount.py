#!/usr/bin/env python3
"""Read IVTFF lines once; source text supplied outside this pack."""
import collections as C
import csv
import functools
import hashlib
import re
import sys
from pathlib import Path

ip, db, out = map(Path, sys.argv[1:4])
version = ['RF1a-n','RF1b-er','ZL3b-n','IT2a-n','VT0e-n']
source = {'RF1a-n': ip/'RF1a-n.txt'} | {v:db/(v+'.txt') for v in version[1:]}
hold = 'f1v f2r f3r f50v f84r f114v'.split()
focus = 'daiin ykaiin okaiin daraiin'.split()
glyph = re.compile(r'[a-z]+\Z')
row = re.compile(r'^<(f\d+[rv]\d?)\.(\d+),([@+*=!?]?\w\w)\s*>\s*(\S.*)$')
meta = re.compile(r'<(?:![^>]*|@H=[^>]*|%|\$)>')
def get(p):
    data = {}
    for line in p.read_text(encoding='utf-8-sig').splitlines():
        m = row.match(line.strip())
        if not m: continue
        f,n,cl,t = m.groups()
        if not cl.endswith(('P0','Pt')): continue
        k=f,int(n)
        assert k not in data
        data[k] = cl, re.sub(r'\s+', '', meta.sub('', t))
    return data

def alternatives(p):
    """Only explicit brackets [a:b] or a single nonalternative bracket.
    Unknown ?/* is literal and never filled by the other edition."""
    options = re.split(r'(\[[^\[\]]+\])',p)
    rx = ''.join('(?:'+'|'.join(map(re.escape, x[1:-1].split(':')))+')' if x.startswith('[') and x.endswith(']') else re.escape(x) for x in options)
    return '^'+rx+'$'

def degree(a,b):
    if a==b:return 'exact'
    if re.fullmatch(alternatives(a), b) or re.fullmatch(alternatives(b),a): return 'explicit-alternative'
    if a.replace(',','.')==b.replace(',','.') or re.fullmatch(alternatives(a.replace(',','.')),b.replace(',','.')) or re.fullmatch(alternatives(b.replace(',','.')),a.replace(',','.')): return 'weak-to-dot'
    return 'different'

lock=get(ip/'author-index.txt')
seen={v:get(p) for v,p in source.items()}
assert sorted(lock)==[('f1r',i) for i in range(1,29)]

out.mkdir(parents=True,exist_ok=True)
def w(fn, head, rows):
    with (out/fn).open('w',encoding='utf-8', newline='') as dest:
        o=csv.writer(dest,delimiter='\t',lineterminator='\n')
        o.writerow(head)
        o.writerows(rows)

def h(s):return hashlib.sha256(s.encode()).hexdigest()

det=[]; matrix=[]; diffs=[]
for v, fol in seen.items():
    d=C.Counter()
    types=C.Counter()
    for (f,n),(a,t) in lock.items():
        b,z = fol.get((f,n), ('',''))
        found=degree(t,z) if b else 'missing'
        d[found]+=1
        types['tag_exact']+=a==b
        types['tag_category']+=a[-2:]==b[-2:]
        det.append((v,f+'.'+str(n),a,b,found,h(t),h(z) if b else ''))
        if found!='exact' or a!=b:
            # Output only numeric edit coordinates, not implied transcriptions.
            left=t.split('.');right=z.split('.') if b else []
            changed=','.join(str(i+1) for i,(x,y) in enumerate(zip(left,right)) if x!=y)
            diffs.append((v,n,a,b,found,len(left),len(right),changed))
    matrix.append((v,len(lock),*(d[k] for k in ('exact','explicit-alternative','weak-to-dot','different','missing')),types['tag_exact'],types['tag_category']))
w('line-summary.tsv','edition rows literal explicit_alt weak_to_dot different missing class_exact category_exact'.split(),matrix)
w('line-lock.tsv','edition locus source_tag control_tag spelling_status source_line_sha256 control_line_sha256'.split(),det)
w('line-differences.tsv','edition line source_tag control_tag spelling_status source_dot_groups comparison_dot_groups differing_same_index_groups'.split(),diffs)

def counts(items):
    group_count=0;excluded=0;nlines=0
    hist=C.Counter()
    for cl, t in items:
        nlines+=1
        for group in re.split(r'\.|<->|<~>|=',t):
            if not group: continue
            if not glyph.fullmatch(group): excluded+=1;continue
            group_count+=1;hist[group]+=1
    return [nlines, group_count, excluded, sum(n for g,n in hist.items() if g.endswith('aiin')),sum(n for g,n in hist.items() if g.startswith('y') and g!='y'),hist['y'], *(hist[g] for g in focus)]
desc=[]
for v, fol in [('source',lock),*seen.items()]:
    for sel in ['f1r', *hold, 'hold-union', 'all-except-f1r', 'all']:
        for cl in ['P0','Pt','P0+Pt']:
            files=[val for (f,n),val in fol.items() if
              (sel==f or (sel=='all') or (sel=='all-except-f1r' and f!='f1r') or (sel=='hold-union' and f in hold)) and (cl=='P0+Pt' or cl==val[0][-2:])]
            desc.append((v,sel,cl,*counts(files)))
w('transfer-opportunities.tsv',['edition','stratum','class','lines','valid_groups','other_groups','aiin_suffix','y_initial_nonisolated','isolated_y',*focus],desc)

from fractions import Fraction
synd=[]
places=[]
pats=(('primary',{'daiin'},{'okaiin'}),('incl_same_gloss_ykaiin',{'daiin'},{'okaiin','ykaiin'}),('reverse_primary',{'okaiin'},{'daiin'}),('reverse_incl_ykaiin',{'okaiin','ykaiin'},{'daiin'}))
def spans(t,weak):
    sep='[.,]' if weak else r'\.'
    for words in re.split(r'<->|<~>|=',t):
        acc=[]
        for g in re.split(sep,words):
            if not glyph.fullmatch(g):
                if acc: yield acc;acc=[]
            else:acc.append(g)
        if acc:yield acc

for v, fol in seen.items():
  for weak in False,True:
    for sel in ('f1r','hold-union','all-except-f1r'):
      pool=[(f,n,x) for (f,n),(c,t) in fol.items() if c.endswith('P0') and (sel==f or (sel=='all-except-f1r' and f!='f1r') or (sel=='hold-union' and f in hold)) for x in spans(t,weak)]
      for label,aa,bb in pats:
        assert not aa & bb
        n=hits=sp=0
        expectation=Fraction(0)
        for f,line,groups in pool:
            if len(groups)<2: continue
            sp+=1;n+=len(groups)-1
            u=sum(g in aa for g in groups);v2=sum(g in bb for g in groups)
            expectation+=Fraction(u*v2,len(groups))
            for x,y in zip(groups,groups[1:]):
                if x in aa and y in bb:
                    hits+=1
                    if not weak: places.append((v,sel,label,f,line,x,y))
        synd.append((v,sel,int(weak),label,sp,n,hits,f'{float(expectation):.8f}'))
w('pair-transfer.tsv','edition scope split_weak comparison uninterrupted_spans exact_adjacent_slots observed within_span_permuted_expectation'.split(),synd)
w('pair-loci.tsv','edition scope comparison folio line form1 form2'.split(),places)

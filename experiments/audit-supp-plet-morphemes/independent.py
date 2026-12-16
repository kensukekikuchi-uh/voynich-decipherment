#!/usr/bin/env python3
"""R77 non-author recheck. Never create source words from a corpus edition."""
import csv
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product, groupby, pairwise
from math import comb, factorial, prod
from pathlib import Path
import re
import sys
import unicodedata

original, author, editions, out = [Path(p) for p in sys.argv[1:5]]
vc = ('RF1a-n', 'RF1b-er', 'ZL3b-n', 'IT2a-n', 'VT0e-n')
holds = ('f1v', 'f2r', 'f3r', 'f50v', 'f84r', 'f114v')
words = ('daiin', 'ykaiin', 'okaiin', 'daraiin')
focus = {'f1r': lambda f: f == 'f1r',
         'hold-union': lambda f: f in holds,
         'all-except-f1r': lambda f: f != 'f1r',
         'all': lambda f: True, **{f:(lambda g,f=f:g==f) for f in holds}}
conditions = {'primary': ({'daiin'},{'okaiin'}),
              'incl_same_gloss_ykaiin':({'daiin'},{'okaiin','ykaiin'}),
              'reverse_primary':({'okaiin'},{'daiin'}),
              'reverse_incl_ykaiin':({'okaiin','ykaiin'},{'daiin'})}
names={v:(author if v=='RF1a-n' else editions)/(v+'.txt') for v in vc}
names['source']=author/'author-index.txt'

def h(b):
    return sha256(b).hexdigest()

def tab(name, headers, data):
    with (out / name).open('w', newline='', encoding='utf-8') as obj:
        w=csv.writer(obj,delimiter='\t',lineterminator='\n')
        w.writerow(headers)
        w.writerows(data)

def load_rows(p):
    rows = {}
    for line in p.read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if not line.startswith('<f'):
            continue
        label, _, raw = line[1:].partition('>')
        key, comma, cl = label.strip().partition(',')
        folio, _, j = key.partition('.')
        if not (comma and cl[-2:] in {'P0','Pt'} and len(cl) in {2,3}
                and cl[:-2] in {'','@','+','*','=','!','?'}
                and j.isdigit() and re.fullmatch(r'f[0-9]+[rv][0-9]?',folio)):
            continue
        def meta(m):
            k = m[0][1:-1]
            return '' if k in {'%', '$'} or k.startswith(('!', '@H=')) else m[0]
        t = ''.join(re.sub(r'<[^<>]+>',meta,raw).split())
        coord = (folio,int(j))
        assert coord not in rows
        rows[coord] = (cl,t)
    return rows

def explicit(t):
    # Enumerate the alternatives as possible exact material, keeping uncertainty literal.
    pieces = re.split(r'(\[[^\[\]]+\])',t)
    seq = [p[1:-1].split(':') if p.startswith('[') and p.endswith(']') else (p,) for p in pieces]
    return frozenset(''.join(ch) for ch in product(*seq))

def comp(a,b):
    # Independent expansion, canonical pairs allow one side to contain explicit alternatives.
    if a==b:
        return 'exact'
    if b in explicit(a) or a in explicit(b):
        return 'explicit-alternative'
    x,y = a.replace(',','.'), b.replace(',','.')
    if x==y or y in explicit(x) or x in explicit(y):
        return 'weak-to-dot'
    return 'different'

def lowercase(s):
    return bool(s) and all('a'<=ch<='z' for ch in s)

def row_groups(s, weak=False):
    return s.replace('<->','.').replace('<~>','.').replace('=','.').replace(',','.' if weak else ',').split('.')

def spans(s,weak=False):
    for segment in s.replace('<->','|').replace('<~>','|').replace('=','|').split('|'):
        for test, run in groupby(row_groups(segment,weak), key=lowercase):
            if test:
                t = tuple(run)
                if len(t)>1:
                    yield t

def chance_zero(l,a,b):
    # Inclusion-exclusion over disjoint directed A-to-B adjacencies between labelled items.
    return sum(((-1)**j*comb(a,j)*comb(b,j)*Fraction(factorial(j)*factorial(l-j),factorial(l))
               for j in range(min(a,b)+1)), Fraction(0))

def checkpoints(tsv):
    with (original/'tables'/tsv).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))

out.mkdir(parents=True,exist_ok=True)
R={v:load_rows(p) for v,p in names.items()}
raw = names['source'].read_bytes()
assert h(raw) == '075472bab40e2d8b2e20e99688e7f4b2892d662a50ce1aa22f450403334189d3'
assert list(R['source'])==[('f1r',i) for i in range(1,29)]
res={}
for r in checkpoints('line-lock.tsv'):
    v,f=r['edition'],r['locus']
    fol,line=f.split('.')
    a,x=R['source'][fol,int(line)]
    b,y=R[v][fol,int(line)]
    expected=(r['source_tag'],r['control_tag'],r['spelling_status'],r['source_line_sha256'],r['control_line_sha256'])
    obs=(a,b,comp(x,y),h(x.encode()),h(y.encode()))
    assert expected==obs,(r,obs)
    counts,mismatch=res.setdefault(v,(Counter(),[]))
    counts[obs[2]]+=1
    if a!=b: mismatch.append(line)
assert len(checkpoints('line-lock.tsv')) == 5*28
tab('INDEX-CHECK.tsv',('edition','literal','explicit_alternative','weak_to_dot','different','same_full_tag','tag_mismatch_lines'),
    ((v,*(c[k] for k in ('exact','explicit-alternative','weak-to-dot','different')),28-len(d),','.join(d))
     for v,(c,d) in res.items()))

oc = []
for r in checkpoints('transfer-opportunities.tsv'):
    v,s,c=r['edition'],r['stratum'],r['class']
    rr=[t for (f,l),(tag,t) in R[v].items() if focus[s](f) and (c=='P0+Pt' or c==tag[-2:])]
    groups=[g for t in rr for g in row_groups(t) if g]
    good=Counter(g for g in groups if lowercase(g))
    obs=(len(rr),good.total(),len(groups)-good.total(),
         sum(n for g,n in good.items() if g.endswith('aiin')),
         sum(n for g,n in good.items() if g.startswith('y') and g!='y'),
         good['y'],*(good[g] for g in words))
    assert obs==tuple(int(r[k]) for k in ('lines','valid_groups','other_groups','aiin_suffix','y_initial_nonisolated','isolated_y',*words)), r
    oc.append((v,s,c,*obs))
tab('OPPORTUNITY-CHECK.tsv',('edition','folio_scope','class','row_count','accepted','ambiguous_or_nonliteral',
    'ends_aiin','y_word_initial','isolated_y',*words),oc)

pc=[]
locs=[]
for r in checkpoints('pair-transfer.tsv'):
    v,s,w,k=r['edition'],r['scope'],int(r['split_weak']),r['comparison']
    left,right=conditions[k]
    ss=[(f,l,sp) for (f,l),(tag,t) in R[v].items() if focus[s](f) and tag.endswith('P0')
        for sp in spans(t,w)]
    cnt=0
    slots=sum(len(sp)-1 for _,_,sp in ss)
    ex=Fraction(0)
    overlap=[]
    for f,l,sp in ss:
        pairs=[(a,b) for a,b in pairwise(sp) if a in left and b in right]
        cnt+=len(pairs)
        a=len([x for x in sp if x in left]); b=len([x for x in sp if x in right])
        if not w:
            locs.extend((v,s,k,f,l,u,g) for u,g in pairs)
        if a and b:
            overlap.append((f,l,len(sp),a,b))
            ex += Fraction(a*b,len(sp))
    assert (len(ss),slots,cnt,f'{float(ex):.8f}') == (int(r['uninterrupted_spans']),int(r['exact_adjacent_slots']),
        int(r['observed']),r['within_span_permuted_expectation']),r
    percent_held = ''
    supports = ''
    if k=='primary' and s=='hold-union':
        pu=1-prod(chance_zero(n,a,b) for f,l,n,a,b in overlap)
        percent_held=f'{pu} (~{100*float(pu):.6f}%)'
        supports=';'.join(f'{f}.{l}:{a}/{b}/{n}' for f,l,n,a,b in overlap)
    pc.append((v,s,w,k,len(ss),slots,cnt,f'{float(ex):.8f}',percent_held,supports))
tab('PAIR-CHECK.tsv',('edition','scope','weak_comma_as_boundary','pattern','scorable_spans','pair_slots',
    'observed','permuted_expected','held_primary_conditional_pr_at_least_one','holds_source_multiplicity_left_right_span_size'),pc)
assert len(locs)==len(checkpoints('pair-loci.tsv'))
for x,y in zip(locs,checkpoints('pair-loci.tsv')):
    assert tuple(map(str,x))==tuple(y.values()),(x,y)

with (original/'markers.tsv').open(encoding='utf-8',newline='') as z:
    marker=list(csv.DictReader(z,delimiter='\t'))
def af(t):
    return ''.join(x for x in unicodedata.normalize('NFC',t) if x.isalpha())
def case_marks(t):
    return sum(0x64b<=ord(c)<=0x64d for c in t)
for kind in ('suffix','prefix'):
    xx=[af(r['arabic']) for r in marker if r['feature']==kind]
    endings = [x[::-1] if kind=='suffix' else x for x in xx]
    invariant=''
    for p in zip(*endings):
        if len(set(p))!=1:
            break
        invariant+=p[0]
    assert invariant==''
    print(kind, len(xx),len(set(xx)), 'nonempty invariant: none', 'explicit written tanwin:',sum(case_marks(x['arabic']) for x in marker if x['feature']==kind))
base=[af(r['arabic']) for r in marker if r['feature']=='suffix' and r['locus']=='f1r.4']
assert base==['دين','يقين']
ending=''.join(a for a,b in zip(base[0][-2:],base[1][-2:]) if a==b)
assert ending=='ين'
aa=[r for r in marker if r['feature']=='suffix' and r['locus']!='f1r.4']
assert sum(af(r['arabic']).endswith(ending) for r in aa)==4
assert sum(all(af(r['arabic']).endswith(ending) for r in aa if r['eva']==e) for e in set(r['eva'] for r in aa))==3
print('verified',len(oc),'opportunity rows;',len(pc),'pair counts/expectations;',len(locs),'literal positions; 140 indexed-source line comparisons')

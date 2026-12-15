"""Exploratory checks after frequency and order results (REVERSE.md)."""
from audit import *
from fractions import Fraction as Fr
from itertools import permutations
header=next(l for l in Path('sources.txt').read_text().splitlines() if l.startswith('core m30supp6.zip '))
z=zipfile.ZipFile(src/header.split()[1])
reg=z.read('supplementary/FLUENCY_GAP_REGISTER.md').decode().splitlines()
assert all('`pha`' in reg[i-1] for i in (90,205))
# Verify actual released field meanings against bare letters.
vk=z2.read('scripts/h12_decoder.py').decode().splitlines()
assert 'silent' in vk[75] and 'Aspiration:' in vk[80]
assert [F(w) for w in ('cphy','opydy','chpdy','shckhh','shckhy','cphyykchhdy')]==['pha','pada','pada','makha','makha','phaagada']
# A: conditional on row-specific p slots with token identities fixed.
xy=['pha','pada']
P=Fr(1);Q=Fr(1);rows=[]
for k,L in old.items():
    m=db17[k]
    if not all(w in m for w in xy):continue
    assert m.count('pha')==m.count('pada')==1
    slots=[i for i,w in enumerate(L) if 'p' in w]
    assert all(m.index(x) in slots for x in xy)
    acts=list(permutations(slots,2))
    f=sum(i==j+1 for i,j in acts);n=len(acts)
    assert sum(i==j-1 for i,j in acts)==f
    P*=Fr(n-f,n)
    Q*=Fr(n-2*f,n)
    rows.append(dict(row='.'.join(k),slots=[i+1 for i in slots],
                     pha=m.index('pha')+1,pada=m.index('pada')+1,
                     ordered=n,reverse=f,bidirectional=f*2))
# B: line-level co-occurrences count all (pha,pada) distinct-token pairs,
# not unique lines. Conditional expected count if shuffling p tokens in strata.
A=defaultdict(Counter)
line_sect={(r[0],r[2],str(r[3])):r[1] for r in R}
spellings=defaultdict(Counter)
unmatched=[]
for k,L in old.items():
    m=db17[k]
    h=A[(line_sect[k],k[2]=='1')]
    p=sum('p' in w for w in L)
    a,b=map(m.count,xy)
    h.update({'slots':p,'ord_pairs':p*(p-1),'pha':a,'pada':b,'actual':a*b})
    for w,W,X in zip(L,m,g[k]):
        if W!=X:unmatched.append(('.'.join(k),w,W,X))
        if W not in xy:continue
        assert 'p' in w
        spellings[W][w]+=1
B={}
total=Fr(0)
for (s,f),c in sorted(A.items()):
    n=c['slots']
    expect=Fr(c['pha']*c['pada']*c['ord_pairs'],n*(n-1)) if n>1 else Fr(0)
    total+=expect
    B[s+('_first' if f else '_other')]={**c,'expected':float(expect)}
out={'A_slots':rows,'A_one_or_more_reverse':str(1-P),'A_one_or_more_either':str(1-Q),
     'B_slots':B,'B_observed':sum(c['actual'] for c in B.values()),'B_expected':float(total),
     'B_pha_pada_spellings':spellings,'V17_different_strings':unmatched}
assert len(rows)==3
print(json.dumps(out,ensure_ascii=False,indent=2))

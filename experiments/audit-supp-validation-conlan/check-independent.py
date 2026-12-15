#!/usr/bin/env python3
"""Independent Conlan verification. No imports from the frozen analysis."""
import hashlib
import itertools as it
import json
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from random import Random
from string import ascii_lowercase

from lxml import html

base = Path(sys.argv[1])  # four exact native-edition files by base name
paper = Path(sys.argv[2]) # exact published HTML
R = {'ch':'th','sh':'sh','qo':'ko','ai':'i','ee':'e','ck':'g'}
D = {'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
     'IT':('IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
     'RF':('RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
     'VT':('VT0e-n.txt','e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426')}

def h(b):
    return hashlib.sha256(b).hexdigest()

def linehash(lines):
    return h(('\n'.join(' '.join(line) for line in lines)+'\n').encode())

def published():
    b=paper.read_bytes()
    assert h(b)=='f66411fc57f23c667eceb52d730c0f38992bbbae0f38c3fd141912181eef7627'
    doc=html.fromstring(b,parser=html.HTMLParser(encoding='utf-8'))
    p=doc.xpath('//div[@class="plain notranslate" and contains(.,"Full Phonetic Translation")]')
    assert len(p)==1
    plain=p[0].text_content()
    before=plain.split('Full Phonetic Translation')[0]
    # Anchor each row to its separate physical plaintext lines; no OCR guess.
    lines=re.findall(r'(?m)^P([123]) L(\d{2})[ \t]*\n([a-z]+(?: +[a-z]+)*)[ \t]*$',plain)
    assert [int(n) for p,n,z in lines]==list(range(1,42))
    assert [p for p,n,z in lines]==list('1'*15+'2'*10+'3'*16)
    raw_metrics=[int(re.search(re.escape(k)+r'\s*\n\s*([\d,]+)',before).group(1).replace(',',''))
                 for k in ['Total word tokens','Total EVA characters (raw)','Total EVA tokens (digraph-aware)','Unique token types']]
    assert raw_metrics==[373,1914,1650,29]
    for a,b in R.items():
        assert f'{a} → {b}' in plain
    rows=tuple(tuple(z.split()) for p,n,z in lines)
    checks=[linehash(z) for z in (rows,rows[:15],rows[15:25],rows[25:])]
    assert checks==[
        'f0a1383586cad2c126130ed8a5fc7593562976394e64d1e07268b101bbde7da5',
        'e51247b52511230d5aef48a67874bc9af38c2a930533d47f9d19b65fd49d2b6f',
        '5585027a4d55bbefd93d4f87ffef7f7599cf6cf3227ce418169660040849ef98',
        'ade78d019baaf5541be34ba889cf33f0271b2edc9327bbbd1fd22e1f197e056c']
    return rows,raw_metrics,checks

def read_ivtff(file):
    loc=[]
    for ln in file.read_text('latin1').split('\n'):
        m=re.match(r'^<f58r\.(\d+),[^\w]P0>\s*(.*)$',ln.rstrip('\r'))
        if not m:
            continue
        i,line=m.groups()
        # Drawing intrusion is a separator; the other explicit angle marks are metadata.
        clean=re.sub('<[^<>]*>','',line.replace('<->','.'))
        loc.append((int(i),clean))
    assert [i for i,t in loc]==list(range(1,42))
    return {
        'split':tuple(tuple(filter(None,re.split(r'[.,]',v))) for i,v in loc),
        'join':tuple(tuple(filter(None,v.replace(',','').split('.'))) for i,v in loc)}

p_left=re.compile('|'.join(R)+'|.')
p_right=re.compile('|'.join(k[::-1] for k in R)+'|.')

@lru_cache(None)
def encode(word,order):
    if order=='L':
        return ''.join(R.get(t,t) for t in p_left.findall(word))
    if order=='R':
        return ''.join(R.get(t,t) for t in (r[::-1] for r in reversed(p_right.findall(word[::-1]))))
    v=word
    for k in order:
        v=re.sub(k,R[k],v)
    return v

def apply(rows,mode):
    return tuple(tuple(encode(w,mode) for w in line) for line in rows)

def editlist(a,b):
    m=len(a); n=len(b)
    M=[[0]*(n+1) for _ in range(m+1)]
    for i in range(m+1):M[i][0]=i
    for j in range(n+1):M[0][j]=j
    for i,j in it.product(range(1,m+1),range(1,n+1)):
        M[i][j]=min(M[i-1][j]+1,M[i][j-1]+1,M[i-1][j-1]+int(a[i-1]!=b[j-1]))
    return M[m][n]

def score(a,b):
    pairs=list(zip(a,b,strict=True))
    return (sum(p==q for p,q in pairs),-sum(editlist(p,q) for p,q in pairs))

def summarize(a,b,lo,hi):
    aa,bb=a[lo:hi],b[lo:hi]
    n,e=score(aa,bb)
    return dict(exact=n,total=hi-lo,without_spaces=sum(''.join(x)==''.join(y) for x,y in zip(aa,bb,strict=True)),
                word_edits=-e,pred_tokens=sum(map(len,aa)),pub_tokens=sum(map(len,bb)))

def words(r):
    return [w for line in r for w in line]

@lru_cache(None)
def raw_guesses(output):
    if not output:
        return frozenset({''})
    raw={output[0]+w for w in raw_guesses(output[1:])}
    for k,v in R.items():
        if output.startswith(v):
            raw.update(k+w for w in raw_guesses(output[len(v):]))
    return frozenset(raw)

@lru_cache(None)
def raw_stats(w):
    return Counter((len(x)-len(w),len(p_left.findall(x))) for x in raw_guesses(w)
                   if encode(x,'L')==w)

def inverse_coefficient(w,n_raw,n_units,fixed):
    W=words(w)
    groups=tuple(Counter(W).items()) if fixed else tuple((x,1) for x in W)
    poly=[(min(k for a,k in raw_stats(x)),raw_stats(x),m) for x,m in groups]
    minunits=sum(low*m for low,_,m in poly)
    maxadd=n_units-minunits
    delta=n_raw-sum(map(len,W))
    assert (maxadd,delta)==(1,72)
    # Direct bounded convolution, no author program or carry-free multiplication.
    row=[[0]*(delta+1) for _ in range(maxadd+1)]
    row[0][0]=1
    for u,p,m in poly:
        nxt=[[0]*(delta+1) for _ in range(maxadd+1)]
        for (e,k),freq in p.items():
            du,de=(k-u)*m,e*m
            if du>maxadd or de>delta:continue
            for j,s in enumerate(row[:maxadd+1-du]):
                for i,a in enumerate(s[:delta+1-de]):
                    if a:
                        nxt[j+du][i+de]+=a*freq
        row=nxt
    return row[maxadd][delta],minunits,len(groups)

def small():
    codes=[''.join(t) for n in (1,2,3) for t in it.product(ascii_lowercase,repeat=n)]
    scan=defaultdict(Counter)
    for x in codes:
        y=encode(x,'L')
        scan[y][len(x)-len(y),len(p_left.findall(x))]+=1
    for y in codes:
        assert scan.get(y,{})=={(extra,k):v for (extra,k),v in raw_stats(y).items() if extra+len(y)<=3}
    return len(codes),len(scan)

P,metrics,hashes=published()
SS={}
for k,(nm,c) in D.items():
    file=base/nm
    assert h(file.read_bytes())==c
    for boundary,seq in read_ivtff(file).items():
        SS[k+boundary]=seq

modes=['L','R']+list(it.permutations(R))
def outputs(lo,hi,target):
    z=defaultdict(Counter)
    for kd,rows in SS.items():
        for mode in modes:
            z[apply(rows[lo:hi],mode)][kd]+=1
    scores={seq:score(seq,target) for seq in z}
    best=max(scores.values())
    tops={seq:z[seq] for seq,m in scores.items() if m==best}
    return dict(classes=len(z),max_score=best,winners=sorted(sum(d.values()) for d in tops.values()),
                winner_edition_types=[dict(v) for v in tops.values()]),tops

train,tops=outputs(0,15,P[:15])
assert train==dict(classes=5,max_score=(12,-8),winners=[2888],
                   winner_edition_types=[{'ITsplit':722,'ITjoin':722,'VTsplit':722,'VTjoin':722}])
fulls=defaultdict(Counter)
top=next(iter(tops))
for kd,src in SS.items():
    for mode in modes:
        if apply(src[:15],mode)==top:
            fulls[apply(src,mode)][kd]+=1
assert len(fulls)==1
pred,wd=next(iter(fulls.items()))
assert wd==next(iter(tops.values()))
assert SS['ITsplit']==SS['ITjoin']==SS['VTsplit']==SS['VTjoin']
p1=summarize(pred,P,0,15); p2=summarize(pred,P,15,25)
p3=summarize(pred,P,25,41); entire=summarize(pred,P,0,41)
assert (p1['exact'],p2['exact'],p3['exact'],entire['exact'])==(12,8,12,32)

def shuffled(data):
    rng=Random(580621)
    parts=[]
    for line in data:
        copy=list(line); rng.shuffle(copy)
        assert Counter(copy)==Counter(line)
        parts.append(tuple(copy))
    return tuple(parts)

itp=apply(SS['ITsplit'],'L')
control_train,positive_winners=outputs(0,15,itp[:15])
positive_tops=set()
for kd,src in SS.items():
    for mode in modes:
        if apply(src[:15],mode) in positive_winners:
            positive_tops.add(apply(src[15:25],mode))
assert len(positive_tops)==1
control=next(iter(positive_tops))
assert control==itp[15:25]
shape=[]; orth=[]
for i,(a,b) in enumerate(zip(pred,P,strict=True),1):
    if a==b:continue
    (shape if ''.join(a)==''.join(b) else orth).append(i)
for seq in SS.values():
    assert seq[22][5]=='qokalchar' and seq[23][5]=='cheoekar'
assert pred[22][5]=='kokalthar' and P[22][5:7]==('kokal','thar')
assert pred[23][5]=='theoekar' and P[23][5]=='theekar'
assert SS['ITsplit'][0][0]=='kor' and SS['ITsplit'][4][0]=='qor' and pred[0][0]==pred[4][0]=='kor'
assert pred[3][3]==P[3][3]==SS['ITsplit'][3][3]=='shalom'
ww=words(P); types=set(''.join(ww))
raw=words(SS['ITsplit']); chunks=[x for w in raw for x in p_left.findall(w)]
unrestricted,minimum,num_slots=inverse_coefficient(P,*metrics[1:3],False)
fixed,minimum_fixed,num_fixed=inverse_coefficient(P,*metrics[1:3],True)
assert (len(ww),len(''.join(ww)),len(types),len(types)+len(R))==(373,1842,19,25)
assert (len(raw),len(''.join(raw)),len(chunks),len(set(chunks)))==(367,1914,1658,25)
assert (minimum,minimum_fixed,num_slots,num_fixed)==(1649,1649,373,283)
assert unrestricted==19246976706688548246163661003046366923092992717600
assert fixed==194617600085349233113353027808813608428370
result=dict(edition_checks={n:k[1] for n,k in D.items()},
    authors_published_hashes=hashes,authors_metrics=metrics,
    rank=train,P1=p1,P2=p2,P3=p3,all_rows=entire,
    controls={'same_mechanical_P2':score(control,itp[15:25])[0],
              'shuffled_mechanical_P2':score(control,shuffled(itp[15:25]))[0],
              'shuffled_printed_P2':score(pred[15:25],shuffled(P[15:25]))[0]},
    pure_spacing_rows=shape,different_character_rows=orth,
    native_IT=dict(tokens=len(raw),letters=len(''.join(raw)),units=len(chunks),types=len(set(chunks))),
    bound=dict(printed_letter_types=len(types),possible_input_units_max=len(types)+len(R),
               printed_characters=len(''.join(ww))),
    inverse=dict(nonempty_short_outputs=small()[1],short_comparisons=18278,minimum=minimum,
                 unrestricted=unrestricted,fixed=fixed,unrestricted_slots=num_slots,dictionary_entries=num_fixed))
print(json.dumps(result,sort_keys=True,indent=2))

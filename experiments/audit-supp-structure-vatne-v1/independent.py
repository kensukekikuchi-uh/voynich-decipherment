#!/usr/bin/env python3
"""Replay diagnostics without importing the object under audit. Counts/digests only."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse
import json
import re
import subprocess
import unicodedata as ud
import fitz
from lxml import etree

p = argparse.ArgumentParser()
for k in ('frozen', 'cipher_inputs', 'marginal_inputs', 'ivt_root', 'v2'):
    p.add_argument(k, type=Path)
a = p.parse_args()
book = a.cipher_inputs / '51Vatne.pdf'
pdf = fitz.open(book)
R = {'ZL': a.ivt_root / 'ZL3b-n.txt', 'IT': a.ivt_root / 'calendar/IT2a-n.txt',
     'RF': a.ivt_root / 'calendar/RF1b-er.txt'}
def hx(q):
    return sha256(q if isinstance(q, bytes) else q.encode()).hexdigest()
def load(k):
    return json.loads((a.frozen / (k+'.json')).read_text())
def letters(s):
    return ''.join(c for c in ud.normalize('NFC',s) if c.isalpha())
def fold(s): return letters(s).lower().replace('ſ','s')
def ij(s): return fold(s).translate(str.maketrans('jv','iu'))
def cons(s): return re.sub('[aeiouywjvæéí]','',fold(s))
def pdftext(f,i):
    return subprocess.check_output(['pdftotext','-layout','-f',str(i),'-l',str(i),str(f),'-'],stderr=subprocess.DEVNULL).decode().splitlines()
def hfile(path):
    return hx(path.read_bytes())
VERSION = {}
for ver,f,expected in [('2021-core',book,323), ('2022-core',a.v2/'key.pdf',15),('2022-list',a.v2/'list.pdf',20)]:
    txt='\n'.join(pdftext(f,1)).lower()
    assert len(fitz.open(f)) == expected
    assert ('version 2' if ver == '2022-core' else 'version 1') in txt
    VERSION[ver] = {'pages':expected,'sha256':hfile(f),'title_page':'Version 2' if ver=='2022-core' else 'Version 1'}
assert '2021.10.15' in '\n'.join(pdftext(book,1))
assert re.search(r'not supposed to function as a validation', '\n'.join(pdftext(book,32)))
assert re.search(r'clusters of letters separated by large spaces', '\n'.join(pdftext(book,61)))

# Independent p23 transcription (rendered titles/typed cells checked, not the stage 2 equivalents).
K=dict(zip('o p d a y f q l e t ch ee n sh r s k i ii m g cph cfh ckh cth'.split(),
           'o p d e é f g h i k l m n R r s t u w rd ch pl fl tl kl'.split()))
assert K==load('p23')
ll={}
for g,(bases,side) in load('LL').items():
    ll[g]=set()
    for base in bases.split():
        if not side: ll[g].add(base)
        if 'R' in side: ll[g]|={base+v for v in ('','e','i','ei','ai')}
        if 'L' in side: ll[g]|={v+base for v in ('','e','i','ei','ai')}

def parse_ivt(path):
    out=defaultdict(dict); ordinal=defaultdict(dict)
    counts={}; last={}
    for m in re.finditer(r'^<f(\d+[rv]\d*)\.(\d+),.P0>[ \t]*(.+)$',path.read_text('latin1'),re.M):
        f,n,z=m.group(1),int(m.group(2)),m.group(3)
        par,line=counts.get(f,(0,0))
        if not par or '<%>' in z or last.get(f):
            par+=1; line=0
        counts[f]=(par,line+1); last[f]='<$>' in z
        assert n not in out[f]
        out[f][n]=z; ordinal[f][(par,line+1)]=n
    return out,ordinal
raw={e:parse_ivt(q) for e,q in R.items()}
raw['RF']=(raw['RF'][0],raw['ZL'][1])
def variants(z):
    # Keep illustration/hard-text cuts as sentinels until selecting a range.
    s=re.sub(r'<[^>]+>', lambda m:'|' if m[0] in ('<->','<~>') else '',z)
    s=re.sub(r'\{[^}]*\}|\[[^]]*\]','?',s).replace('!','').replace('%','')
    chunks=s.split(',')
    for cuts in product(('.', ''),repeat=len(chunks)-1):
        yield tuple(x for x in re.split(r'([|])|\.',chunks[0]+''.join(d+c for d,c in zip(cuts,chunks[1:]))) if x)
@lru_cache(None)
def range_at(e,f,pa,li,start,end,strict=False):
    rows,pos=raw[e]
    n=pos.get(f,{}).get((pa,li))
    if n not in rows.get(f,{}) or not 0<start<=end: return ()
    out=set()
    for t in variants(rows[f][n]):
        # Numbering counts letter groups, not sentinels.
        ids=[i for i,s in enumerate(t) if s!='|']
        if end>len(ids): continue
        piece=t[ids[start-1]:ids[end-1]+1]
        if strict and '|' in piece: continue
        word=''.join(x for x in piece if x!='|')
        if re.fullmatch('[a-z]+',word): out.add(word)
    return tuple(out)

def count(s,t,k):
    levels=[Counter() for _ in range(len(s)+1)]; levels[0][0]=1
    for i,Z in enumerate(levels[:-1]):
        for g,A in k.items():
            if not s.startswith(g,i): continue
            for j,ct in Z.items():
                for o in A:
                    if t.startswith(o,j): levels[i+len(g)][j+len(o)]+=ct
    return levels[-1][len(t)]
LIT={g:(v,) for g,v in K.items()}
CASE={g:(v.lower(),) for g,v in K.items()}
ROMAN={g:b|{K[g].lower()} for g,b in ll.items()}
SK={g:{cons(o) for o in b} for g,b in ll.items()}

x=pdftext(book,44)
pairs=[(letters(x[i]),letters(x[i+1])) for i in range(2,28,5)]
s=''.join(w.lower() for w,y in pairs)
t=''.join(y for w,y in pairs)
sha44=hx(''.join(x+'\t'+y+'\n' for x,y in pairs))
assert sha44=='e8f62f6359bfe671a7c40e395d609dc67bda819db45cdde8f31e26cf76ae6584'
DOC44={'lengths':[len(s),len(t)], 'paired_sha256':sha44,
       'six_static_matches':[bool(count(x.lower(),y,LIT)) for x,y in pairs], 'editions':{}}
for e in ['print',*R]:
    if e=='print': w=s
    else:
        assert all(n in raw[e][0]['9v'] for n in range(1,5))
        w=''.join(re.sub('[^a-z]','',re.sub(r'<[^>]+>','',raw[e][0]['9v'][n])) for n in range(1,5))
    DOC44['editions'][e]={'diffs':[(i,x,y) for i,(x,y) in enumerate(zip(s,w),1) if x!=y],
                          'complete_paths':[count(w,t,LIT),count(w,t.lower(),ROMAN),count(w,cons(t),SK)]}
assert len(s)==176 and len(t)==149

def spans(page):
    out=[]
    for block in page.get_text('rawdict', flags=0)['blocks']:
        for line in block.get('lines',()):
            for s in line['spans']:
                x,y=s['origin']
                text=''.join(v['c'] for v in s['chars'])
                if text.strip():out.append((x,y,s['font'],text))
    return out
def tables():
    all_print={}
    for n in range(63,324,2):
        page=pdf[n-1]; words=spans(page)
        if not any(s.strip()=='Cipher' and y<190 for x,y,f,s in words):continue
        walls=[d['rect'] for d in page.get_drawings() if d['rect'].height>140 and d['rect'].width<1]
        if len(walls)<4:continue
        xs=sorted({round(w.x0,1) for w in walls})
        top=min(w.y0 for w in walls)
        cols=[]
        for left,right in zip(xs[:3],xs[1:4]):
            lines=[]
            for y,x,f,s in sorted((round(y,2),round(x,2),f,s) for x,y,f,s in words if left<x<right and top+1<y<518):
                if not lines or y-lines[-1][0]>3: lines.append((y,[]))
                lines[-1][1].append((x,f,s))
            cols.append([(y,' '.join(s.strip() for x,f,s in sorted(q)).strip(),'+'.join(dict.fromkeys(f for x,f,s in sorted(q)))) for y,q in lines])
        fo=cols[0][0][1] if cols[0] else ''
        py,pos,_=next((z for z in cols[0][1:] if z[1].strip('/').strip()), (None,'',''))
        ay,e,g=cols[1][0] if cols[1] else (None,'','')
        by,r,_=cols[2][0] if cols[2] else (None,'','')
        m=re.fullmatch(r'p(\d+)\s*l(\d+)\s*w\s*(\d+)(?:\s*[-–]\s*(\d+))?',pos,re.I)
        f=fo.replace(' ','').removeprefix('f')
        bad=set()
        if not re.fullmatch(r'\d+[rv]\d*',f):bad.add('face')
        if not m:bad.add('coordinate')
        if g!='Voynich-EVAHandA' or not re.fullmatch('[a-zA-Z ]+',e):bad.add('source')
        if not re.fullmatch('[A-Za-zéÉ ()\\-]+',r) or not letters(r):bad.add('roman')
        if None in (py,ay,by) or max(abs(ay-py),abs(ay-by))>8:bad.add('alignment')
        co=tuple(map(int,(*m.groups()[:3],m[4] or m[3]))) if m else None
        all_print[n]=(f,co,bad,e,r,(py,ay,by))
    return all_print
rows=tables()
audit=load('audit')['fields']
assert set(rows)=={int(n) for n in audit}
for n,(f,co,bad,e,r,b) in rows.items():
    filed=audit[str(n)]
    assert f==filed['face'] and (list(co) if co else None)==filed['loc'] and set(filed['flag'])==bad
    assert list(b)==filed['baselines'] and hx(e+'\t'+r)==filed['signature']
seen={63,65,67,73,75,77,93,95}
faces={row[0] for row in rows.values() if 'face' not in row[2]}
def stats(keep,strict):
    n=0; elig=0; valid=0; cnt=Counter(); lost=[]
    for pg,z in rows.items():
        if not keep(pg):continue
        n+=1
        f,co,bad,e,r,_=z
        if bad:continue
        elig+=1
        eva=fold(e)
        a1=letters(r)
        p23=bool(count(eva,a1,LIT))
        case=bool(count(eva,a1.lower(),CASE))
        targets={m:range_at(m,f,*co,strict) for m in R}
        hit=[eva in c for c in targets.values()]
        sub=[any(eva in w for w in c) for c in targets.values()]
        if not any(targets.values()):lost.append(pg)
        else:valid+=1
        cnt.update({'full':any(hit),'fullAll':all(hit),'part':any(sub),'partAll':all(sub),
                    'p23':p23,'p23case':case,'full_p23':any(hit) and p23,
                    'fullAll_p23':all(hit) and p23,'full_p23case':any(hit) and case,
                    'fullAll_p23case':all(hit) and case})
        for alt in faces-{f}:
            ws={w for m in R for w in range_at(m,alt,*co,strict)}
            cnt.update({'otherValid':bool(ws),'otherFull':eva in ws,'otherPart':any(eva in w for w in ws)})
    return {'firstRows':n,'eligible':elig,'rawLocator':valid,'missingRawLocator':lost,**cnt}
measure={}
for strict in (False,True):
    measure[str(strict)]={'since67':stats(lambda n:n>=67,strict), 'exclude8':stats(lambda n:n not in seen,strict)}

# Frozen p/b performance, then separately omitted table locators/print-to-raw discrepancies.
def pb(e,r):
    bits=[]; e=fold(e); r=fold(r)
    while e:
        g=next((e[:n] for n in (3,2,1) if e[:n] in K),None)
        if g is None:return None
        bits.append(g);e=e[len(g):]
    tokens=[]; marks=[]
    for i,g in enumerate(bits):
        start=len(tokens)
        c=K[g].lower()
        when=('cph' if g=='cph' else 'p_ch' if bits[i+1:i+2]==['ch'] else 'p_other') if g in ('p','cph') else ''
        if when:
            marks.append((when,start))
            c='_'+c[1:]
        tokens.extend(c)
    if not re.fullmatch(''.join('[pb]' if x=='_' else x for x in tokens), r):return None
    return [(w,r[i]) for w,i in marks] or None
frozen=load('forecast')
allp={};prosep={}
for pg,(f,co,bad,e,r,_) in rows.items():
    if pg not in seen and not bad and 'p' in e.lower(): allp[pg]=pb(e,r)
assert set(allp)=={int(k[3:]) for k in frozen['plant']}
for pg,rect in allp.items():
    orig=frozen['plant']['tab'+str(pg)]
    assert rect==([tuple(x[:2]) for x in orig['obs']] if 'obs' in orig else None)
for label in frozen['rows']:
    n,y=map(int,label.split('_'))
    W=spans(pdf[n-1]); Ws=[(x,h,f,s) for x,h,f,s in W if abs(round(h)-y)<=0 and 'Voynich' in f and 'p' in s.lower()]
    assert Ws
    right=Ws[0][0]>=390
    upper=sorted([(x,t) for x,h,f,t in W if abs(h-y)<1 and (x>=390)==right and 'Voynich' in f and (n!=39 or x<460)])
    lower=sorted([(x,t) for x,h,f,t in W if 10<=h-y<17 and (x>=390)==right and (n!=39 or x<460)])
    u=' '.join(t for x,t in upper);r=' '.join(t for x,t in lower)
    prosep[label]=pb(u,r)
    orig=frozen['rows'][label]
    assert prosep[label]==([tuple(x[:2]) for x in orig['obs']] if 'obs'in orig else None)
    if label=='42_101':
        proc=pb(u.split()[2],re.split('–',r)[1])
def pbstats(seq):
    items=[(k,v) for z in seq if z for k,v in z]
    tall=Counter(k+'='+v for k,v in items)
    cases=[[int(v==b) for b in ['p','p' if k=='p_other' else 'b','b','b' if k=='p_other' else 'p']] for k,v in items]
    return {'matched_eligible':sum(bool(q) for q in seq),'slots':len(items),
            'tally':dict(tall),'correct':list(map(sum,zip(*cases)))}
out1=list(prosep.values()); out2=list(allp.values())
def hasraw(pg,exact=True):
    f,co,_,e,r,_=rows[pg]
    words=set(w for m in R for w in range_at(m,f,*co,True))
    return fold(e) in words if exact else bool(words)
pred={'pp33_42':pbstats(out1),'tables':pbstats(out2),'primary':pbstats(out1+out2),
      'plus42_isolate':pbstats(out1+out2+[proc]),
      'only_tables_with_locator':pbstats([v for pg,v in allp.items() if hasraw(pg,False)]),
      'only_tables_with_exact_EVA_at_locator':pbstats([v for pg,v in allp.items() if hasraw(pg)]),
      'remove_missing_table_locator_only':pbstats(out1+[v for pg,v in allp.items() if hasraw(pg,False)])}
# Delimiting a consecutive manuscript passage never treats editorial supplements as historical words.
def local(s):return etree.QName(s).localname
A=etree.parse(str(a.marginal_inputs/'MS-ADD-09308.xml'), etree.XMLParser(no_network=True,resolve_entities=False))
def flatten(node):
    k=local(node)
    if k=='expunction':return ''
    if k in ('unclear','gap','supplied'):return ' # '
    if k=='lb':return '\n'
    return (node.text or '')+''.join(flatten(c)+(c.tail or '') for c in node)
def english(by_page):
    sections=[]
    for child in A.find('.//{*}body/{*}div'):
        k=local(child)
        if k=='pb':
            face=child.get('n'); continue
        if k!='ab' or not re.fullmatch(r'\d+[rv]',face) or face in ('1r','89v','90r','90v'):continue
        words=[]; prev_hyphen=False
        for l in flatten(child).split('\n'):
            if not l.strip():continue
            wrds=[ij(w.lower().replace('þ','th').replace('ȝ','ʒ')) if w!='#' else '#'
                  for w in re.findall(r'[^\W\d_]+|#',l,re.UNICODE)]
            if by_page and prev_hyphen and wrds and wrds[0]!='#' and words and words[-1]!='#':
                words[-1]+=wrds.pop(0)
            words.extend(wrds)
            if not by_page:
                sections.extend(' '.join(seg.split()) for seg in ' '.join(words).split('#') if seg.strip())
                words=[]
            prev_hyphen=l.rstrip().endswith('-')
        if by_page:
            sections.extend(' '.join(chars) for seg in ' '.join(words).split('#') if (chars:=seg.split()))
    return sections
# Per-section regex enumeration; separate strategy from the original trie/ending-position graph.
opt={g:{ij(x) for x in y} for g,y in ll.items()}
@lru_cache(None)
def atomizations(s):
    if not s:return ((),)
    return tuple((g,)+rest for g in opt if s.startswith(g) for rest in atomizations(s[len(g):]))
def pattern(s,split):
    alts=[' ?'.join('(?:'+'|'.join(sorted(W)) + ')' for W in (opt[g] for g in a))
          if split else ''.join('(?:'+'|'.join(sorted(W))+')' for W in (opt[g] for g in a))
          for a in atomizations(s)]
    return '(?:'+'|'.join(alts)+')' if alts else '(?!)'
S={};P={}
for e in raw:
    V=[]
    for i in range(1,5):
        for z in raw[e][0]['9v'][i].split('<->'):
            for w in variants(z):
                assert all(re.fullmatch('[a-z]+',q) for q in w)
                V.append(w)
    S[e]={g for w in V for g in w}
    P[e]={t for w in V for t in zip(w,w[1:])}
S['union']=set.union(*S.values());P['union']=set.union(*P.values())
comp={}
for by_page in (False,True):
    sec=english(by_page)
    tokens=[w for s in sec for w in s.split()]
    vocabulary=set(tokens)
    subject=' # '.join(' '+s+' ' for s in sec)
    co={}
    for flex in (False,True):
        pat={g:pattern(g,flex) for g in S['union']}
        observed={g for g,pr in pat.items() if re.search(' '+pr+' ',subject)}
        two={(g,h) for g,h in P['union'] if re.search(' '+pat[g]+' '+pat[h]+' ',subject)}
        co[str(flex)]={e:[len(observed&S[e]),len(S[e]),len(two&P[e]),len(P[e])] for e in S}
    @lru_cache(None)
    def standalone(s): 
        q=re.compile(pattern(s,False))
        return any(q.fullmatch(w) for w in vocabulary)
    def freelink(s):
        accepted={0}
        for end in range(1,len(s)+1):
            if any(standalone(s[i:end]) for i in list(accepted) if i<end):accepted.add(end)
        return len(s) in accepted
    # m=1 reproduces original. Keep all words of possible length via regex and forward split.
    co['lexicon_standalone']=sum(standalone(s) for s in S['union'])
    co['lexicon_free_join']=sum(freelink(s) for s in S['union'])
    comp['page' if by_page else 'line']={'tokens':len(tokens),'types':len(vocabulary),**co}
out={'versions':VERSION,'p44':DOC44,'census':measure,'p_b':pred,'external_witness':comp}
print(json.dumps(out, indent=2, ensure_ascii=False, sort_keys=True))


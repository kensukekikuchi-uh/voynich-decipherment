"""Independent Franke R66: extract only EVA and reference labels, no medical fields."""
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
import re
import sys
from lxml import html

D, F = map(Path,sys.argv[1:3])
H=lambda s:sha256(s.encode()).hexdigest()
read = {}
for item in csv.DictReader((F/'SOURCES.tsv').read_text().splitlines(),delimiter='\t'):
    raw=(D/item['path']).read_bytes()
    assert sha256(raw).hexdigest()==item['sha256'],item['input']
    if item['scope']!='image': read[item['input']]=raw
clean=lambda n:' '.join(n.text_content().split())
word=re.compile(r'^[a-z]+$')
limits=re.compile(r'\(>\s*([\d,]+)x\)')
location=re.compile(r'f\s*\.?\s*(\d+)\s*([rv])\s*(\d*)')
def bas(f):
    return re.sub(r'([rv])[0-9]+$',r'\1',f)
def coords(f):
    if f=='fRos':return (85,'v')
    z=re.fullmatch(r'f(\d+)([rv])\d*',f)
    return int(z[1]),z[2]

def docparse(raw):
    node=html.fromstring(raw)
    heading=''
    published={}; index=[]; inverse=[]; repeated={}
    for el in node.iter():
        if el.tag in ('h2','h3','h4'):
            heading=clean(el)
        elif el.tag=='p' and heading.startswith('5.2 '):
            t=re.fullmatch(r'Line\s+(\d+):\s*([a-z ]+)',clean(el))
            if t:repeated[int(t[1])]=tuple(t[2].split())
        elif el.tag=='table':
            rows=el.xpath('./tr|./thead/tr|./tbody/tr')
            if not rows:continue
            headers=list(map(clean,rows[0].xpath('./th|./td')))
            sec=heading.split()[0] if heading else ''
            S=range(1,len(rows))
            if 'Diplomatic EVA Transcription' in headers:
                fol='f'+re.search(r'Folio ([0-9]+[vr]\d*)\b',heading)[1]
                assert sec.startswith('6.')
                j=headers.index('Diplomatic EVA Transcription')
                for i in S:
                    cs=rows[i].xpath('./td')
                    r=int(re.search(r'\d+',clean(cs[0]))[0])
                    v=tuple(clean(cs[j]).split())
                    assert all(word.fullmatch(x) for x in v)
                    assert (sec,fol,r) not in published
                    published[(sec,fol,r)]=v
            if headers[0]=='EVA Lemma' or headers[0]=='English Technical Term':
                inv=headers[0]=='English Technical Term'
                for i in S:
                    cells=rows[i].xpath('./td')
                    reference=clean(cells[-1])
                    if inv and not limits.search(reference):continue
                    coll= inverse if inv else index
                    alias=tuple(sorted({tuple(t.strip().split()) for t in clean(cells[1 if inv else 0]).split('/')}))
                    assert all(word.fullmatch(v) for words in alias for v in words)
                    coll.append(('R' if inv else 'L',sec,len(coll)+1,alias,reference))
    return published,index,inverse,repeated
examples,lemmas,reverse,chapter5=docparse(read['monograph'])
assert len(examples)==22 and len(lemmas)==95
precodes={tuple(clean(x).split()) for x in html.fromstring(read['hildesheim']).xpath('//code|//pre')}
public_structure=clean(html.fromstring(read['validation']))
assert 'qokedy × 2 – dal – qokedy × 2' in public_structure
assert '5.3 Example: f78r' in public_structure
TEST=('qokedy','qokedy','dal','qokedy','qokedy')
canon_repeats=list(r for (_,f,r),v in examples.items() if f=='f1r' and r in chapter5 and v==chapter5[r])
external_repeats=list(r for (_,f,r),v in examples.items() if f=='f1r' and v in precodes)
fold=defaultdict(list)
for (sec,f,r),v in examples.items():fold[f].append([r,len(v),H(' '.join(v))])
@dataclass(frozen=True)
class Row:
    panel: str
    line: int
    role: str
    body: str
    def rid(self):
        return f'{self.panel}.{self.line}'
recognize=re.compile(r'^<(f(?:[0-9]+[rv][0-9]*|Ros))\.(\d+),(.)(\w\w)>[ \t]*(.*)')
def transcripts(raw,include_invalid=False):
    all_rows=defaultdict(list)
    tt=raw.decode('latin1')
    nwrap=len(re.findall(r'/\r?\n/',tt))
    tt=re.sub(r'/\r?\n/\s*','',tt)
    ni=0
    for line in tt.splitlines():
        m=recognize.fullmatch(line)
        if not m:continue
        p,n,valid,r,t=m.groups()
        if valid=='!':
            ni+=1
            if not include_invalid:continue
        t=re.sub(r'<(?!!?[-~]>)[^>]*>','',t.strip())
        all_rows[bas(p)].append(Row(p,int(n),r,t))
    return all_rows, dict(file_wrapped_loci=nwrap,flagged_invalid=ni)
def row_tokens(t,split_comma=True):
    t=re.sub(r'<[-~]>','.',t)
    if split_comma:t=t.replace(',','.')
    else:t=t.replace(',','')
    return tuple(x for x in t.split('.') if x)
def ranged(b,k,offer_rosette=True):
    if k in ('f85v','f86r') and k not in b and offer_rosette:
        return b.get('fRos',[])
    r=b.get(bas(k),[])
    return r if k==bas(k) else [x for x in r if x.panel==k]
def windows(seq,k):
    return [seq[i:i+k] for i in range(len(seq)-k+1)]
def has(row,v):
    return any(v in windows(row_tokens(row.body,s),len(v)) for s in (True,False))
def options(t):
    # Each question mark, extended EVA code or unknown glyph I occupies at most one slot here.
    # Actual IVTFF readings may represent an uncertain number, ligature or blank: no manuscript claim.
    t=re.sub(r'@[0-9]+;','?',re.sub(r'<[-~]>','',t)).translate(str.maketrans("I","?","{}'.,"))
    z=tuple(tuple(m[1].split(':')) if m[1] is not None else (m[2],) for m in re.finditer(r'\[([^\]]*)\]|([a-z?])',t))
    rendered=''.join('['+':'.join(v)+']' if len(v)>1 else v[0] if v else '' for v in z)
    # Square brackets with a single branch are representational: no significance.
    assert not re.sub(r'\[[a-z?:]*\]|[a-z?]', '',t),(t[:120],rendered[:120])
    return z

class Pattern:
    def __init__(self,pat):
        self.n=len(pat)
        self.fin=1<<(len(pat)-1)
        self.any=self.fin*2-1
        a={}
        for j,c in enumerate(pat):a[c] = a.get(c,0)|(1<<j)
        self.allow=a
    def match(self,opt,anchored=False):
        if not self.n:return False
        states=0
        fresh=1
        if anchored:
            # Reserve bit0 as a valid empty prefix. Once reading begins it cannot restart.
            states=1
            for group in opt:
                next_states=0
                for ways in group:
                    v=states
                    for c in ways:
                        v=((v & (self.any if c=='?' else self.allow.get(c,0)))<<1)
                        if not v:break
                    next_states|=v
                states=next_states
                if not states:return False
            return bool(states & (self.fin*2))
        for group in opt:
            suffixes=0
            for t in group:
                v=states
                for c in t:
                    v=((v<<1)|fresh) & (self.any if c=='?' else self.allow.get(c,0))
                    if v & self.fin:return True
                suffixes|=v
            states=suffixes
        return False
assert Pattern('cab').match(options('c[a:d]b'))
assert Pattern('abb').match(options('c[a:d]b')) is False
assert Pattern('ab').match(options('a.?b'))
assert Pattern('cab').match(options('c[a:d]b'),anchored=True)
assert Pattern('ab').match(options('c[a:d]b'),anchored=True) is False
def has_variants(r,v):
    for s in (True,False):
        for a in windows(row_tokens(r.body,s),len(v)):
            if all(Pattern(q).match(options(x),anchored=True) for x,q in zip(a,v)):
                return True
    return False
def by_role(rows):
    return [r for r in rows if r.role in ('P0','Pt','P1')]
def selected(r,n):
    return r[n-1:n]

BOOKS={}
FRAME={}
FLAT={}
CH6={}
positive={}
for edition in ('ZL','IT','RF'):
    Book,diag=transcripts(read[edition],include_invalid=True)
    BOOKS[edition]=Book
    FRAME[edition]=diag
    Flat = {f:options(''.join(row.body for row in rr)) for f,rr in Book.items()}
    FLAT[edition]=Flat
    out={}
    for (sec,f,n),v in examples.items():
        rows=ranged(Book,f)
        scopes=dict(nominal=[r for r in rows if r.line==n], P0_order=selected([r for r in rows if r.role=='P0'],n),
                    body_order=selected(by_role(rows),n), anywhere=rows)
        w={k:{'available':bool(rr),'n_possible':len(rr),'whole':any(row_tokens(r.body,s)==v for r in rr for s in (True,False)),
              'word_window':any(has(r,v) for r in rr),
              'variants':any(has_variants(r,v) for r in rr)} for k,rr in scopes.items()}
        p=Pattern(''.join(v))
        w['selected_face_flat']=p.match(Flat[f])
        w['any_face_flat']=sum(p.match(o) for o in Flat.values())
        vocab={t for r in rows for s in (True,False) for t in row_tokens(r.body,s) if word.fullmatch(t)}
        w['words_anywhere']=[sum(t in vocab for t in v),len(v)]
        out[sec+':'+str(n)]=w
    CH6[edition]=out
    d={}
    for immediate in (True,False):
        for split in (True,False):
            count=Counter()
            others=defaultdict(set)
            ge3=[]
            occ=[]
            for f,rr in Book.items():
                for row in rr:
                    if row.role!='P0':continue
                    pieces=(re.split(r'<[-~]>',row.body) if immediate else [row.body])
                    for seg_i,seg in enumerate(pieces,1):
                        ts=row_tokens(seg,split)
                        for a in range(len(ts)-len(TEST)+1):
                            if ts[a:a+len(TEST)]==TEST:
                                occ.append([row.rid(),seg_i,a+1])
                        for t,g in groupby(ts):
                            n=sum(1 for _ in g)
                            if t=='qokedy':
                                count[n]+=1
                                if n>=3:ge3.append([row.rid(),seg_i,n])
                            elif word.fullmatch(t) and n>=2:
                                others[n].add(t)
            d[f'{immediate}/{split}']=dict(run_hist=dict(count),triples_or_more=ge3,
                    different_tokens_by_run={n:len(v) for n,v in sorted(others.items())},
                    five_exact_word_window_at=occ)
    d['five_flat_faces']=[f for f,osp in Flat.items() if Pattern(''.join(TEST)).match(osp)]
    positive[edition]=d

# Positive/negative controls from true ZL windows, by the prescribed SHA selector.
control_rows=[]
for (sec,f,n),v in examples.items():
    P0=[r for r in ranged(BOOKS['ZL'],f) if r.role=='P0']
    for r in selected(P0,n):
        a=row_tokens(r.body,True)
        opt=[(H(f'FDM66|{sec}|{n}|{r.rid()}|{i}'),q) for i,q in enumerate(windows(a,len(v)),1) if all(word.fullmatch(t) for t in q)]
        if opt:
            control_rows.append((f,r,min(opt)[1]))
ctrl={}
for edition,Book in BOOKS.items():
    a=b=c=0
    for j,(f,r,g) in enumerate(control_rows):
        wrong=next(control_rows[(j+n)%len(control_rows)][0] for n in range(1,len(control_rows)+1) if control_rows[(j+n)%len(control_rows)][0]!=f)
        a+=any(q.rid()==r.rid() and has(q,g) for q in ranged(Book,f))
        b+=any(has(q,g) for q in ranged(Book,f))
        c+=any(has(q,g) for q in ranged(Book,wrong))
    ctrl[edition]=[len(control_rows),a,b,c]

def refs(s):
    m=list(location.finditer(s))
    labs=['f'+''.join(x.groups()) for x in m]
    f=limits.search(s)
    cutoff=int(f[1].replace(',','')) if f else None
    if len(m)==2 and re.fullmatch(r'\s*[-–—]\s*',s[m[0].end():m[1].start()]):
        return [],tuple(labs),cutoff
    assert not cutoff
    return list(dict.fromkeys(labs)),None,None
def hist(rows,aliases):
    exact=prefix=substr=eligible=0
    for row in rows:
        ts=row_tokens(row.body,True)
        eligible+=sum(bool(word.fullmatch(z)) for z in ts)
        for k,alias in groupby(sorted(aliases,key=len),len):
            a=list(alias)
            for w in windows(ts,k):
                exact+= w in a
                prefix+=any(all(p.startswith(t) for p,t in zip(w,x)) for x in a)
                substr+=any(all(t in p for p,t in zip(w,x)) for x in a)
    return dict(exact=exact,prefix=prefix,substr=substr,whole_eligible_EVA_word_tokens=eligible)
Lex={}
Ranges={}
taken=set()
for kind,sec,n,aliases,s in lemmas+reverse:
    face,region,cutoff=refs(s)
    key=(aliases,tuple(face),region,cutoff)
    if key in taken:continue
    taken.add(key)
    ident=kind+str(n)
    for j,f in enumerate(face):
        if kind!='L': continue
        scope={}
        for e,Book in BOOKS.items():
            rr=ranged(Book,f)
            subset=FLAT[e].get(bas(f))
            if f in ('f85v','f86r') and f not in Book:
                subset=FLAT[e].get('fRos',())
            elif f!=bas(f):
                subset=options(''.join(r.body for r in rr))
            counts=hist(rr,aliases)
            scope[e]=dict(available=bool(rr), exact=counts['exact'], permissive=any(Pattern(''.join(a)).match(subset or ()) for a in aliases))
        Lex[f'{ident}:{f}']=dict(first_or_later='first' if not j else 'later',face=f,editions=scope)
    if region:
        a,b=map(coords,region)
        Ranges[ident]=dict(region=region, threshold=cutoff, editions={})
        for ed,Book in BOOKS.items():
            fcs={f for f in Book if a<=coords(f)<=b}
            Ranges[ident]['editions'][ed]=dict(faces=len(fcs), **hist([r for f in fcs for r in Book[f]],aliases))
summ={}
for ed,B in BOOKS.items():
    summ[ed]={}
    for label in ('first','later'):
        dat=[(i,x['face'],x['editions'][ed]) for i,x in Lex.items() if x['first_or_later']==label]
        summ[ed][label]={'all_references':len(dat), 'available':sum(x['available'] for i,f,x in dat), 'lack':[(i,f)for i,f,x in dat if not x['available']],
                         'exact_hits':sum(x['exact']>0 for i,f,x in dat), 'boundaryless_hits':sum(x['permissive'] for i,f,x in dat)}
valid_only,_=transcripts(read['IT'],include_invalid=False)
it_book=BOOKS['IT']
changed_faces=[f for f in it_book if it_book[f] != valid_only[f]]
sensitivity={}
for f in changed_faces:
    old=it_book[f]
    new=valid_only[f]
    removed=[r.rid() for r in old if r not in new]
    q=options(''.join(r.body for r in new))
    x=options(''.join(r.body for r in old))
    sensitivity[f]=dict(removed=removed,
          chapter6_old=[H(' '.join(p)) for p in examples.values() if Pattern(''.join(p)).match(x)],
          chapter6_new=[H(' '.join(p)) for p in examples.values() if Pattern(''.join(p)).match(q)],
          apposite_lexical={})
    for kind,sec,n,a,s in lemmas+reverse:
        face,region,cutoff=refs(s)
        if not (f in face or (region and coords(region[0])<=coords(f)<=coords(region[1]))):
            continue
        old_hist=hist(old,a)
        new_hist=hist(new,a)
        old_bool=any(Pattern(''.join(v)).match(x) for v in a)
        new_bool=any(Pattern(''.join(v)).match(q) for v in a)
        if old_hist['exact']!=new_hist['exact'] or (f in face and old_bool!=new_bool):
            sensitivity[f]['apposite_lexical'][f'{kind}{n}']=dict(old=old_hist['exact'],new=new_hist['exact'],
                                                   old_flat=old_bool,new_flat=new_bool)
print(json.dumps(dict(figure_inputs=FRAME, invalid_locus_sensitivity=sensitivity,
                      chapter6_source=fold, chapter5_duplicate=canon_repeats,
                      hildesheim_duplicate=external_repeats, chapter6=CH6, controls=ctrl,
                      validation_5=positive, lex_count=len(lemmas), lexical_ref_count=len(Lex), lexical=summ, ranges=Ranges),
                 ensure_ascii=False,indent=2))

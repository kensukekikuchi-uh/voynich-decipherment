#!/usr/bin/env python3
"""Badem's published e-placement predicates; no inference of plaintext or process state."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
from lxml import html
from pathlib import Path
import csv
import json
import re
import sys

base=Path(sys.argv[1])
here=Path(__file__).resolve().parent
R=json.loads((here/'RULES.json').read_text())
with (here/'CORE-SOURCES.tsv').open() as f:
    for src in csv.DictReader(f,delimiter='\t'):
        assert sha256((base/src['file']).read_bytes()).hexdigest()==src['sha256'],src['file']

raw=(base/'badem-v3.html').read_bytes()
assert sha256(raw).hexdigest()==R['author_document_sha256']
page=html.fromstring(raw,parser=html.HTMLParser(encoding='utf-8'))
html_ns='//div[contains(concat(" ",normalize-space(@class)," ")," plain ") and contains(.,"Syntactic Transition Formula")]'
part=page.xpath(html_ns)
assert len(part)==1
s=' '.join(part[0].text_content().split())
assert 'Version: 3' in s and 'November 6, 2026' in s
sub=s.split('Syntactic Transition Formula of the Condenser Operator',1)[1].split('Formal Pre-Decision Rule',1)[0]
A=tuple(R['type_A_feed']); AR=tuple(R['type_A_receiver']); B=tuple(R['type_B_previous_ends']); BL=set(R['type_B_run_lengths'])
assert f"({', '.join(A)})" in sub and f"({', '.join(AR)})" in sub
assert all(('-'+i) in sub.split('Position Type B',1)[1] for i in B)
assert 'Folio 108v' in sub and 'Folio 39r' in sub
core=tuple(sorted(R['core_digraphs_or_trigraphs']+R['core_singles'],key=lambda x:(-len(x),x)))
ex1=set(R['exclude_direct_and_ranges'])
ex2={int(number) for number in re.findall(r'(?i)(?<![A-Za-z0-9])(?:f|folios?\s+|fol\.\s*)(\d{1,3})[rv](?:[1-6])?(?![A-Za-z0-9])',s)}
excluded=ex1|ex2
choices={'ZL3b':'ZL3b-n.txt','IT2a':'IT2a-n.txt','RF1b-er':'RF1b-er.txt','VT0e':'VT0e-n.txt'}

GR=re.compile('|'.join(core))
@lru_cache(None)
def glyph(w):
    if not w or not w.isascii() or not w.isalpha() or not w.islower():return None
    seq=tuple(GR.findall(w))
    if ''.join(seq)!=w:return None
    return seq

loc=re.compile(r'^<(f(\d+)[rv][1-6]?)\.(\d+),([@+*=])P0>\s*(.*)$')
heading=re.compile(r'^<(f\d+[rv][1-6]?)>\s*.*?\$Q=([A-Z])')
def read(name):
    rr=[]; quires={}
    for row in (base/name).read_text(encoding='latin1').splitlines():
        z=heading.match(row)
        if z:
            quires[z[1]]=z[2]
        z=loc.match(row)
        if z:
            fol,num,n,t,e=z.groups()
            rr.append(Line(fol,int(num),int(n),t,e.strip()))
    assert rr
    return rr,quires

@dataclass(frozen=True)
class Line:
    fol:str
    num:int
    n:int
    link:str
    s:str

def edited(s):
    s=s.replace('<->','.{{GAP}}.')
    s=re.sub(r'(?i)<!plant[^>]*>', '.{{GAP}}.',s)
    # Explicit format metadata can disappear; do not join a word across an attached note.
    end='<$>' in s
    s=s.replace('<$>','').replace('<%>','')
    s=re.sub(r'(?<=[a-z])<![^>]*>(?=[a-z])', '#',s)
    s=re.sub(r'<![^>]*>','',s)
    return s.strip(),end

@lru_cache(None)
def parts(line,weak,s_break):
    s,end=edited(line.s)
    if weak:
        s=s.replace(',','.')
    segments=[]
    for z in s.split('{{GAP}}'):
        out=[]
        for w in filter(None,(p.strip() for p in z.split('.'))):
            gu=glyph(w)
            if (not s_break) or gu is None or not any(g=='s' for g in gu[:-1]):
                out.append(w);continue
            left=''
            for k,v in enumerate(gu):
                left+=v
                if (v=='s' and k<len(gu)-1) or k==len(gu)-1:
                    out.append(left);left=''
        segments.append(tuple(out))
    return tuple(segments),end

def word_known(t):
    return t if t is not None and glyph(t) is not None else None

def first_last(z,at_first):
    outer=z[0] if at_first else z[-1]
    return word_known(outer[0 if at_first else -1]) if outer else None

def adjacent(a,b):
    return a.fol==b.fol and b.n==a.n+1 and b.link=='+' and not edited(a.s)[1]

def idx_lines(rows):
    return {(ln.fol,ln.n):ln for ln in rows}

@dataclass(frozen=True)
class Run:
    fol:str
    n:int
    w:str
    slot:int
    at:int
    count:int
    prv:str|None
    nxt:str|None
    block:tuple[str,...]
    block_slot:int

    @property
    def l(self): return self.w[:self.at]

    @property
    def r(self): return self.w[self.at+self.count:]

    @property
    def location(self):
        if not self.l and not self.r: return 'isolated'
        if not self.l: return 'initial'
        if not self.r: return 'terminal'
        return 'internal'

def profiles(rows,weak=False,cross=False,s_break=False,drop_long_words=False):
    idx=idx_lines(rows)
    counts=Counter()
    for ln in rows:
        if ln.num in excluded:
            continue
        counts['lines']+=1
        x,end=parts(ln,weak,s_break)
        a=idx.get((ln.fol,ln.n-1))
        z=idx.get((ln.fol,ln.n+1))
        explicit_prv=None; explicit_nxt=None
        if cross and a is not None and adjacent(a,ln) and x[0]:
            explicit_prv=first_last(parts(a,weak,s_break)[0],False)
        if cross and z is not None and adjacent(ln,z) and x[-1]:
            explicit_nxt=first_last(parts(z,weak,s_break)[0],True)
        offset=0
        for b,bs in enumerate(x):
            for i,w in enumerate(bs):
                ver=glyph(w)
                if ver is None:
                    counts['omitted_noncore_or_marked_forms']+=1
                    continue
                if drop_long_words and 'eeee' in w:
                    counts['excluded_words_with_any_long_run']+=1
                    continue
                counts['eligible_core_word_tokens']+=1
                v=word_known(bs[i-1]) if i else (explicit_prv if not b else None)
                n=word_known(bs[i+1]) if i+1<len(bs) else (explicit_nxt if b+1==len(x) else None)
                for m in re.finditer('e+',w):
                    yield Run(ln.fol,ln.n,w,i+offset+1,m.start(),len(m[0]),v,n,bs,i)
            offset += len(bs)
    yield counts

def evaluation(run,mode):
    w=run.w; l=run.l; r=run.r
    if mode=='anycore':
        return (bool(l) if l else bool(run.prv) if run.prv else None,
                bool(r) if r else bool(run.nxt) if run.nxt else None)
    rcv=r.startswith(AR)
    if l:
        return l.endswith(A),rcv
    if run.count not in BL:
        return False,rcv
    if run.prv is None:
        return None,rcv
    return run.prv.endswith(A if mode=='b_plus' else B),rcv

def group_fail(run,l,r):
    if l is False:
        if run.l: return 'noninitial_feed_not_listed'
        if run.count not in BL: return 'initial_one_e'
        return 'initial_multirun_previous_not_listed'
    if l is True and r is False:
        return 'valid_feed_receiver_absent_or_not_listed'
    if l is True and r is True:
        return 'both_match'
    return 'unknown_left_or_right'

def split_ineq(k):
    return 'yes' if k is True else 'no' if k is False else 'unknown'

def folsort(s):
    m=re.fullmatch(r'f(\d+)([rv])([1-6]?)',s)
    return (int(m[1]),m[2],m[3])

def short(run):
    return {'folio':run.fol,'row':run.n,'word':run.w,'slot':run.slot,'run_at':run.at,'e_count':run.count,
            'previous':run.prv,'next':run.nxt,'left_inside':run.l,'right_inside':run.r,'position':run.location}

def mode_roll(rows,quires,weak,cross,s_break,mode, retain=False, drop_long_words=False):
    total=Counter(); markrows=set(); markfolios=set(); grouped=defaultdict(Counter); per_cat=defaultdict(Counter)
    heads=Counter(); enders=Counter(); hits={}
    for config in profiles(rows,weak,cross,s_break,drop_long_words):
        if isinstance(config,Counter):
            total.update(config)
            continue
        run=config
        if run.count>3:
            total['outside_maximal_run_length']+=1
            continue
        total['eligible_runs']+=1
        markrows.add((run.fol,run.n));markfolios.add(run.fol)
        l,r=evaluation(run,mode)
        desc=group_fail(run,l,r)
        cats=grouped[run.location]; verdict=per_cat[desc]
        for c in (total,cats,per_cat['ALL']):
            c['n']+=1; c[f'left_{split_ineq(l)}']+=1
            c[f'right_{split_ineq(r)}']+=1
            ba=(l and r) if l is not None else None
            c[f'bilateral_given_left_known_{split_ineq(ba)}']+=1
        verdict['n']+=1
        if 'feed_not' in desc and run.l:
            # Table-2 decomposition uses actual visible primitive units.
            heads[glyph(run.l)[-1]]+=1
        if l is True and r is False:
            # More exact detail: missing inside target vs first disallowed core unit.
            enders[glyph(run.r)[0] if run.r else '<word end>']+=1
        if retain:
            # Robust transfer candidates must be unique within the textual line.
            if sum(lnw==run.w for lnw in run.block)==1 and desc not in ('both_match','unknown_left_or_right'):
                k=(run.fol,run.n,run.w,run.at,desc)
                hits[k]=run
    summary=dict(counts=total,locations=grouped,decisions=per_cat,failed_initial_unit_counts=heads,
                 bad_receiver_first_unit_counts=enders,distinct_pages_with_runs=len(markfolios),
                 distinct_P0_lines_with_runs=len(markrows))
    return summary,hits

def reference_controls(rows):
    """Exact expected values under conditional, within-token or within-line relocation."""
    z={a:dict(n=0,obs_left=0,obs_right=0,obs_both=0,left=Fraction(0),right=Fraction(0),both=Fraction(0),slots=0) for a in 'AB'}
    for run in profiles(rows):
        if not isinstance(run,Run) or run.count>3:
            continue
        if run.location=='internal':
            g0=glyph(run.l); g1=glyph(run.r)
            assert g0 is not None and g1 is not None
            base=g0+g1
            pts=[]
            for k in range(1,len(base)):
                a,b=''.join(base[:k]),''.join(base[k:])
                if a.endswith('e') or b.startswith('e'):
                    continue
                pts.append((a.endswith(A),b.startswith(AR)))
            if len(pts)<2:continue
            t=z['A']; t['n']+=1; t['slots']+=len(pts)
            l,r=evaluation(run,'literal')
            t['obs_left']+=l; t['obs_right']+=r; t['obs_both']+=l and r
            t['left']+=Fraction(sum(x for x,y in pts),len(pts))
            t['right']+=Fraction(sum(y for x,y in pts),len(pts))
            t['both']+=Fraction(sum(x and y for x,y in pts),len(pts))
        elif run.location=='initial' and run.count in BL and run.r.startswith(AR) and run.prv is not None and run.block_slot>0:
            pool=[w for j,w in enumerate(run.block) if j!=run.block_slot and glyph(w) is not None]
            if len(pool)<2:continue
            t=z['B']; t['n']+=1;t['slots']+=len(pool)
            l,r=evaluation(run,'literal')
            assert l is not None and r
            t['obs_left']+=l;t['obs_right']+=r;t['obs_both']+=l
            q=Fraction(sum(w.endswith(B) for w in pool),len(pool))
            t['left']+=q;t['right']+=1;t['both']+=q
    for t in z.values():
        for name in ('left','right','both'):
            q=t.pop(name)
            t[f'expected_{name}_rate']=float(q/t['n'])
            t[f'expected_{name}_count_exact']=str(q)
    return z

def planted():
    pos=[(None,w) for w in ('qokeedy','cthres','oeey','oeees','olkeeeary','chepy')]+[('qokeedar','eeedy'),('qol','eeedy')]
    neg=[(None,'aedy'),('chedy','eeedy'),(None,'che')]
    rows=[]
    for prev,w in pos+neg:
        m=list(re.finditer('e+',w)); assert len(m)==1
        run=Run('f0r',1,w,1,m[0].start(),len(m[0][0]),prev,None,(prev,w) if prev else (w,),1 if prev else 0)
        a,b=evaluation(run,'literal')
        rows.append((prev,w,a,b))
    assert all(a and b for prev,w,a,b in rows[:len(pos)])
    assert not any(a and b for prev,w,a,b in rows[len(pos):])
    return rows

def control_pos(rows):
    t={}
    for f,n,prv,w in [('f39r',3,'qokeedar','eeedy'),('f108v',48,'qol','eeedy')]:
        named=[]; anywhere=[]
        for line in rows:
            if line.fol!=f:continue
            for block in parts(line,False,False)[0]:
                if any((a,b)==(prv,w) for a,b in zip(block,block[1:])):
                    anywhere.append(line.n)
                    if line.n==n:named.append(n)
        t[f'{f}.{n}']={'named_locus':bool(named),'all_folio_lines':anywhere}
    return t

records={}; sets={}; Q={}
for key,file in choices.items():
    corpus,qui=read(file); Q[key]=qui
    pre=control_pos(corpus)
    settings={'literal_strong':(False,False,False,'literal'),
              'literal_cross_P0_only':(False,True,False,'literal'),
              'literal_comma_and_cross_P0':(True,True,False,'literal'),
              'literal_s_split_and_cross_P0':(False,True,True,'literal'),
              'B_previous_any_Afeed_cross_P0':(False,True,False,'b_plus'),
              'any_core_edges_cross_P0':(False,True,False,'anycore')}
    rr={}
    for n,(weak,cross,s_break,mode) in settings.items():
        summary,sites=mode_roll(corpus,qui,weak,cross,s_break,mode,n=='literal_strong')
        rr[n]=summary
        if n=='literal_strong':
            # Occurrence of exactly one copy of the target word across the full line,
            # not merely its segment. Repeat names will not be stitched across editions.
            ix=idx_lines(corpus)
            sites={k:run for k,run in sites.items()
                if sum(lnw==run.w for b in parts(ix[(run.fol,run.n)],False,False)[0] for lnw in b)==1}
            sets[key]=sites
    rr['literal_posthoc_discard_words_with_any_long_run']=mode_roll(corpus,qui,False,False,False,'literal',drop_long_words=True)[0]
    records[key]={'eligible_P0_folios_with_input_rows':len({l.fol for l in corpus if l.num not in excluded}),
                  'published_B_loci':pre,'modes':rr,'conditional_controls':reference_controls(corpus)}

shared=set.intersection(*(set(z) for z in sets.values()))
shared=sorted(shared,key=lambda k:(folsort(k[0]),k[1],sets['ZL3b'][k].slot,k[3],k[4]))
agree=defaultdict(list)
for k in shared:
    fol,n,w,i,type_=k
    if type_=='initial_multirun_previous_not_listed':
        if len({vals[k].prv for vals in sets.values()})!=1:continue
    agree[type_].append(k)
survey={}
for type_,ks in agree.items():
    uniq=set(k[2] for k in ks); leaves={k[0] for k in ks}
    quires={Q['ZL3b'].get(f) for f in leaves}-{None}
    v=[]
    for k in ks:
        if len(v)>=8:break
        r=sets['ZL3b'][k]
        if folsort(r.fol)[0] in {folsort(x['folio'])[0] for x in v} or r.w in {x['word'] for x in v}:
            continue
        row=short(r); row['slots_by_edition']={n:ss[k].slot for n,ss in sets.items()}
        row['quire']=Q['ZL3b'].get(r.fol)
        row['old_editions_agree_previous']=len({ss[k].prv for ss in sets.values()})==1
        v.append(row)
    survey[type_]=dict(stable_candidate_runs=len(ks),unique_words=len(uniq),unique_surfaces=len(leaves),
        physical_leaf_numbers=len({folsort(f)[0] for f in leaves}),quires=len(quires),
        above_reporting_recurrence_threshold=len(uniq)>=3 and len({folsort(f)[0] for f in leaves})>=3 and len(quires)>=2,
        selected_first_two=v[:2],next_in_fixed_order=v[2:])

res={'published_controls':planted(),'exclusion_predeclared':sorted(ex1),'exclusion_from_source_form':sorted(ex2),
     'excluded_folio_numbers':sorted(excluded),'textual':records,'cross_edition_failures':survey}
print(json.dumps(res,ensure_ascii=False,sort_keys=True,indent=2))

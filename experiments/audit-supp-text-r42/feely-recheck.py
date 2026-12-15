#!/usr/bin/env python3
"""Nonauthor independent scorer for round42-feely-table; only private input reads."""
from collections import Counter, defaultdict
from functools import cache
from itertools import product
from pathlib import Path
import argparse
import hashlib
import json
import re

MANIFEST='6845f6f877fe73d9bbe9dd957a10bc8f331783c045012b79c5686b246abae01c'
LETTERS='abcdefghiklmnopqrstuwxyz'
NATIVE_INPUT={
 'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')
}
FOCAS=('f76v','f84r')
MODES=(('ledger',False),('printed-end',False),('relaxed-width',False),
       ('ledger',True),('relaxed-width',True))
MAP={
    'a':('s','o','f','u','b'), 'e':('c','m'), 'o':('f','o','b','u'), 'd':('i',),
    'k':('e',), 't':('e','er','re'), 'q':('p',), 'l':('l','n','unt'),
    'y':('n','unt','r'), 'r':('t','a'), 's':('a','t','d'),
    'iiin':('m','n'), 'iin':('m','n'), 'in':('m','n'),
    'ch':('cc','cm','mc','mm'), 'sh':('cc','cm','mc','mm','gc','gm','hc','hm'),
    **{g:tuple('nd der per rum hum me tinc und undr perm em mer'.split()) for g in ('ckh','cth','cph','cfh')}
}
SCANNER = re.compile(r'iiin|iin|in|ckh|cth|cph|cfh|ch|sh|[a-z]')
normalize = lambda w: w.casefold().replace('v','u').replace('j','i')
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def verify(folder):
    assert sha(folder/'SHA256SUMS')==MANIFEST
    rows=(folder/'SHA256SUMS').read_text().splitlines()
    for line in rows:
        h,f = line.split(maxsplit=1)
        assert sha(folder/f)==h
    return len(rows)

def load(root,e):
    name,h=NATIVE_INPUT[e]; p=root/name
    assert sha(p)==h
    result={}
    for line in p.read_text(encoding='latin1').splitlines():
        if not (line.startswith(('<f76v.','<f84r.','<f78r.')) and '>' in line):
            continue
        front,back=line.split('>',1)
        pref,cls=front[1:].split(',')
        locus=int(pref.split('.')[1])
        folio=pref.split('.')[0]
        if folio=='f78r' and (not cls.endswith('Lt') or locus not in (1,2,44,45,46,47)):
            continue
        if folio in FOCAS and not cls.endswith('P0'):
            continue
        fragments=[]
        for line_section in re.split(r'<[-~]>',back.strip()):
            line_section=re.sub(r'<[^>]*>','',line_section)
            # Empty delimiter padding not a readable EVA word.
            fragments.append([w if w.isascii() and w.isalpha() and w.islower() else None
                              for w in line_section.split('.') if w])
        k=(folio,locus,cls)
        assert k not in result
        result[k]=tuple(tuple(x) for x in fragments)
    return result

@cache
def symbols(word):
    assert word.isascii() and word.isalpha() and word.islower()
    return tuple(m.group() for m in SCANNER.finditer(word))

@cache
def vocabulary(g,mode,is_last,n):
    val = MAP.get(g,())
    if g=='y' and is_last and mode in ('printed-end','relaxed-width'):
        val+=('ntr',)
    if not val and mode=='relaxed-width':
        return ('?',)
    shift = {ord(c):LETTERS[(i+n)%24] for i,c in enumerate(LETTERS)}
    return tuple(v.translate(shift) for v in val)

@cache
def deletion(word,latin,mode,n):
    G=symbols(word)
    maps=tuple(vocabulary(g,mode,i==len(G)-1,n) for i,g in enumerate(G))
    # Reverse recursion: for a given emitted suffix, keep the rightmost possible
    # target cursor, leaving maximum room for preceding chunks.
    @cache
    def best(end,cursor):
        if not end:
            return 0
        ans=-1
        for emitted in maps[end-1]:
            p=cursor
            for literal in emitted[::-1]:
                p = p-1 if literal=='?' else latin.rfind(literal,0,p)
                if p<0: break
            if p<0: continue
            chunk=best(end-1,p)
            if chunk>=0: ans=max(ans,chunk+len(emitted))
        return ans
    x=best(len(G),len(latin))
    return None if x==-1 else len(latin)-x

def synthetic(l):
    # A different exact preimage search, in emitted-chunk length order.
    # Greedy parsing of concatenated cells is rechecked on each accepted path.
    choices=tuple((g,v) for g,b in MAP.items() for v in sorted(set(b)))
    @cache
    def can_do(i):
        if i==len(l): return True
        return any(l.startswith(p,i) and can_do(i+len(p)) for _,p in choices)
    def rows(i,w):
        if i==len(l):
            if deletion(w,l,'ledger',0)==0:
                yield w
            return
        for g,b in choices:
            if l.startswith(b,i) and can_do(i+len(b)):
                yield from rows(i+len(b),w+g)
    return next(rows(0,''),None) if can_do(0) else None

def positive_and_comparands(folder):
    j=json.loads((folder/'latin-register.json').read_text())
    named=[('heading',[j['heading']]),('first_two_lines',j['first_two_lines'])]
    ref={}
    sites={}
    for name,parts in named:
        for ix,line in enumerate(parts,1):
            for i,seq in enumerate(zip(line,line[1:],line[2:]),1):
                if None in seq:continue
                k=f'{name}:{ix}:{i}'
                ref[k]=tuple(map(normalize,seq))
                sites[k]=tuple(f'{name}:{ix}:{l}' for l in range(i,i+3))
    inver={} ; keys={}
    for key,seq in ref.items():
        words=tuple(synthetic(l) for l in seq)
        if None in words:continue
        good=[shift for shift in range(24) if all(deletion(w,l,'ledger',shift)==0 for w,l in zip(words,seq))]
        keys[key]=good
        inver[key]=words
    return ref,inver,keys,sites

def selftest():
    # Brute force Cartesian chunks versus independent suffix dynamic program.
    scored=0
    for w in ('ao','okchdy','do','shos','oher','cy','dchedaly','sok','qotch'):
        for latin in ('in','arbo','and','uox','icest','marco','femmin','perm','immcisnntr'):
            s=symbols(w)
            for mode in ('ledger','printed-end','relaxed-width'):
                for shift in (0,3):
                    def subseq(v):
                        i=0
                        for c in v:
                            if i>=len(latin): return False
                            i=i if c=='?' else latin.find(c,i)
                            if i<0:return False
                            i+=1
                        return True
                    paths=product(*(vocabulary(g,mode,i==len(s)-1,shift) for i,g in enumerate(s)))
                    best=max((len(x) for v in paths if subseq(x:=''.join(v))),default=None)
                    assert deletion(w,latin,mode,shift) == (None if best is None else len(latin)-best)
                    scored+=1
    return scored

def locus_training(rows):
    ref={
        1:'femminino',2:'femmin',44:'istsnfunduntr',45:'immcisnntr',
        46:'festoinstnututntr',47:'festsn'
    }
    data={}
    for (f,i,kind),arr in rows.items():
        if f!='f78r':continue
        rec={'n_layout_fragments':len(arr),
             'word_counts':list(map(len,arr)),'letter_deletions_from_figure_under_modes':None}
        if len(arr)==1 and len(arr[0])==1 and arr[0][0]:
            rec['letter_deletions_from_figure_under_modes']={k:deletion(arr[0][0],ref[i],k,0) 
                                                            for k in ('ledger','printed-end','relaxed-width')}
        data[f'f78r.{i}']=rec
    return data

def calc(r,folio,ref,inver):
    rows=[(k[1],spans) for k,spans in r.items() if k[0]==folio]
    n0=[]
    for n,rec in rows:
        for i,line in enumerate(rec,1):
            for j,w in enumerate(zip(line,line[1:],line[2:]),1):
                n0.append((n,i,j,w))
    n_clear=[(n,i,j,w) for n,i,j,w in n0 if all(w)]
    n_ledg=[(n,i,j,w) for n,i,j,w in n_clear if all(g in MAP for x in w for g in symbols(x))]
    counts={'P0_rows':len(rows),'raw_3word_windows':len(n0),'clear_EVA_windows':len(n_clear),
            'ledger_complete_3word_windows':len(n_ledg)}
    def compatible(a,b,m,shift,tolerant):
        p=deletion(a,b,m,shift)
        return p is not None and (p*20<=7*len(b) if tolerant else p==0)
    results={}
    for m,t in MODES:
        key=m+(':35pct' if t else ':literal')
        valid=n_clear if m=='relaxed-width' else n_ledg
        all_hits=[0]*24; calibrated=[0]*24
        joint=[]; partial1=[]; partial2=[]; partial2_consecutive=[]
        diag=defaultdict(set) if m=='relaxed-width' and t else None
        for s in range(24):
            nhits=nc=n1=n2=n2c=0
            for n,i,j,w in valid:
                h=[]; combos=[]
                for tag,L in ref.items():
                    v=tuple(compatible(a,b,m,s,t) for a,b in zip(w,L))
                    combos.append(v)
                    if s==0 and diag is not None:
                        for k,b in enumerate(v):
                            if b: diag[L[k]].add((n,i,j+k))
                    if all(v):
                        h.append(tag)
                n1+=any(any(x) for x in combos)
                n2+=any(sum(x)>=2 for x in combos)
                n2c+=any((x[0] and x[1]) or (x[1] and x[2]) for x in combos)
                if h:
                    nhits+=1;nc+=bool(set(h)&inver.keys())
                    if s==0:joint.append((n,i,j,h))
            all_hits[s]=nhits;calibrated[s]=nc
            partial1.append(n1);partial2.append(n2);partial2_consecutive.append(n2c)
        results[key]={'candidate_windows':len(valid),'counts_by_shift':all_hits,
                         'exactly_encodable_target_counts_by_shift':calibrated,'identity_hits':joint}
        counts[key+'_post_hoc_partial_windows'] = {'1_of_3':partial1,'2_of_3':partial2,
                                                   '2_contiguous_of_3':partial2_consecutive}
        if diag is not None:
            counts['relaxed_35pct_identity_post_hoc_distinct_word_positions']={k:len(v) for k,v in diag.items()}
    return counts,results

def run(folder,transcr):
    n=verify(folder)
    brute=selftest()
    refs,constructed,recovered,sites=positive_and_comparands(folder)
    prev=json.loads((folder/'results.json').read_text())
    q=prev['independent_held_leaf']
    assert len(refs)==q['n_target_sequences']
    assert len(constructed)==q['n_inverse_controls_encodable']
    # Constructed paths need not be the same spelling as the source's canonical
    # examples; comparison asks if a path exists and whether shift 0 recognises it.
    for v in q['inverse_controls']:
        k=v['control']
        assert (k in constructed)==v['complete']
        assert len(v['remaining_exact_rotations'])==int(k in constructed)
        assert recovered.get(k,[])==v['remaining_exact_rotations']
    allout={}
    for e in NATIVE_INPUT:
        rows=load(transcr,e)
        prior=prev['figure_training'][e]
        result=locus_training(rows)
        for p in prior:
            x=result[p['locus']]
            assert p['n_layout_fragments']==x['n_layout_fragments']
            assert p['letter_deletions_from_figure_under_modes']==x['letter_deletions_from_figure_under_modes']
        measured={}
        for f in FOCAS:
            c,m=calc(rows,f,refs,constructed)
            z=q['faces'][e][f]
            assert all(c[k]==v for k,v in z.items() if k!='matched')
            assert {k:v for k,v in m.items()}==z['matched']
            assert all(v['counts_by_shift']==[0]*24 for v in m.values())
            measured[f]={'recalculated':m,'window_counts_and_post_hoc':c}
        allout[e]={'native_training':result,'held_faces':measured}
    group_counts=Counter(':'.join(k.split(':')[:-1]) for k in refs)
    inverse_group_counts=Counter(':'.join(k.split(':')[:-1]) for k in constructed)
    all_sites=set().union(*map(set,sites.values()))
    enc_sites=set().union(*(set(x) for k,x in sites.items() if k in constructed))
    return {'manifest_members_verified':n,'brute_cases':brute,'latin':{
            'three_word_windows':len(refs),'windows_by_unit':dict(group_counts),
            'distinct_printed_occurrence_sites_in_any_window':len(all_sites),
            'synthetic_positives':len(constructed),
            'synthetic_positives_by_unit':dict(inverse_group_counts),
            'distinct_printed_occurrence_sites_in_a_synthetic_window':len(enc_sites),
            'literal_roundtrip_rotations':recovered,
            'published_letter_outputs_not_in_reconstruction':{
                k:all(k not in val for val in MAP.values()) for k in ('ne','ex','st','um','undu')}
            },'editions':allout}

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('frozen_round42',type=Path);ap.add_argument('frozen_research_root',type=Path)
    q=ap.parse_args()
    print(json.dumps(run(q.frozen_round42,q.frozen_research_root),sort_keys=True,indent=2))

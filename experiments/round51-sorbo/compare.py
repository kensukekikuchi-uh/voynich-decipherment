#!/usr/bin/env python3
"""Compare the displayed source layer, not recipes, hidden mapper or translation."""
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path
from hashlib import sha256
import re, json, subprocess, sys

PROPOSED = 'efbacb958c48346a8524586597ce2a07249b6c8ee5f9b7df67f422bfbb5aacde'
ZL = 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
IT = '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'
RF = 'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'
Z2 = 'c7ffff9e1f3ecbec174e234c04f056b2bec14f8d722726c456f108e2c7060db5'
HELD='f44r f44v f46r f46v f94r f94v f95r1 f95r2 f95v1 f95v2'.split()

def integrity(path,h):
    assert sha256(path.read_bytes()).hexdigest()==h,path

def published(pdf, span, a, b, rows):
    opts=['pdftotext','-f',str(span[0]),'-l',str(span[1]),'-layout',str(pdf),'-']
    t=subprocess.check_output(opts,text=True)
    t=t[t.index(a)+len(a):t.index(b,t.index(a)+len(a))]
    w={}
    prev=None
    for ln in t.splitlines():
        s=ln.strip()
        if not s or s.startswith(('STANZA','COLOPHON','TG17M','§')): continue
        m=re.match(r'^L(\d+):\s+(.*)',s)
        if m:
            prev=int(m[1]); s=m[2]; w[prev]=[]
        elif prev is None or not re.match(r'^[a-z]+(?:\s*·|\s+←|$)',s): continue
        s=s.split('←',1)[0].split(' [',1)[0]
        w[prev].extend(re.findall(r'[a-z]+',s))
    assert list(w)==list(range(1,rows+1))
    assert all(w.values())
    return {k:tuple(v) for k,v in w.items()}

def read(path):
    all_lines=defaultdict(dict)
    for ln in path.read_bytes().decode('latin-1').splitlines():
        m=re.match(r'^<(f\d+[vr]\d*)\.(\d+),([+@=*])P0>\s*(.*)',ln)
        if not m: continue
        fp,num,sty,raw=m.groups()
        norm=re.sub(r'<[^>]+>', '.', raw).replace('{','').replace('}','')
        canonical=re.sub(r'\[([^:\[\]]+):[^\[\]]+\]', r'\1', norm)
        split=lambda x:tuple(s for s in re.split('[.,]+',x.strip()) if s)
        n=int(num)
        assert n not in all_lines[fp]
        all_lines[fp][n]=(sty,split(canonical),split(norm),raw)
    return all_lines

def sratio(left,right):
    return round(SequenceMatcher(None,left,right,autojunk=False).ratio(),4)

def value(versions, gword):
    return dict(first_choice=versions[1][-1], source=versions[2][-1], author=gword, equal=versions[1][-1]==gword)

def summary(A, author_face, raw):
    B=raw[author_face]
    plain={k:x[1] for k,x in B.items()}
    same_lines=sorted(n for n in A if n in B and A[n]==B[n][1])
    all_full_line=defaultdict(list)
    for f,v in raw.items():
        for n,x in v.items():
            all_full_line[x[1]].append(f'{f}.{n}')
    shift=[[k,m] for k,x in A.items() for m,y in plain.items() if x==y and k!=m]
    above=['f45r','f93r']; peer=above[1-above.index(author_face)]
    other={k:all_full_line.get(x,[]) for k,x in A.items() if not (k in B and x==plain[k])}
    own_fp={k:[(m,sratio(x,y)) for m,y in plain.items()] for k,x in A.items()}
    peer_fp={k:[(m,sratio(x,y[1])) for m,y in raw[peer].items()] for k,x in A.items()}
    rowbest=lambda q:max(q,key=lambda x:x[1])
    both={k:dict(same_ordinal_ratio=sratio(x,plain[k]) if k in plain else None,
                 best_same=rowbest(own_fp[k]), best_other=rowbest(peer_fp[k]),exact_elsewhere=other.get(k,[]))
          for k,x in A.items()}
    ganchor=8 if author_face=='f45r' else 29
    # Positive sanity control: actual exact same row must score 1.0 without smoothing.
    assert all(sratio(x,x)==1.0 and loc in all_full_line[x]
               for loc,x in ((f'{author_face}.{k}',y) for k,y in plain.items()))
    stats=dict(src_rows=len(A), target_P0_rows=len(B), same_ordinal_exact=same_lines, 
               same_leaf_displaced=shift, published_duplicates=dups(A),
               exact_in_other_target_face={k:[l for l in all_full_line.get(x,[]) if l.startswith(peer+'.')]
                                          for k,x in A.items() if any(l.startswith(peer+'.') for l in all_full_line.get(x,[]))},
               manuscript_paragraph_starts=[n for n,x in B.items() if x[3].startswith('<%>') or x[0]=='@'],
               manuscript_paragraph_ends=[n for n,x in B.items() if '<$>' in x[3]],
               known_anchor=value(B[ganchor],A[ganchor][-1]),
               author_marker_rows={k:sum(t.endswith('g') for t in x) for k,x in A.items() if x[-1].endswith('g')},
               aligned_token_slots=sum(len(x) for x in A.values()), original_line_scores=both)
    return stats

def dups(A):
    seq=defaultdict(list)
    for k,x in A.items(): seq[x].append(k)
    return [q for q in seq.values() if len(q)>1]

def gforms(body):
    s=tuple(body.split(':')) if body and not body.startswith('[') else (body,)
    v=s[0]
    # Resolve one IVTFF alternative only for counting possible terminal markers.
    m=re.search(r'\[([^\[\]]+)\]',v)
    possibilities=[v] if not m else [v[:m.start()]+x+v[m.end():] for x in m[1].split(':')]
    return possibilities

def count_held(raw):
    d={}
    for f in HELD:
        B=raw.get(f,{})
        definite=[]; maybe=[]; all_g=[]; ends=[]; denom=0
        for n,_x in B.items():
            parts=_x[2]
            denom+=len(parts)
            for i,s in enumerate(parts,1):
                g=[x for x in gforms(s) if re.fullmatch('[a-z]+',x) and x.endswith('g')]
                if s.endswith('g') and re.fullmatch('[a-z]+',s):
                    definite.append([n,i,'standalone' if s=='g' else 'embedded'])
                    if i==len(parts):ends.append([n,'standalone' if s=='g' else 'embedded'])
                elif g:
                    maybe.append([n,i])
                if re.fullmatch('[a-z]+',s) and 'g' in s: all_g.append([n,i])
        d[f]=dict(p0_lines=len(B), raw_word_slots=denom, definite_g_word_end=definite,
                  possible_alternate_g_word_end=maybe, definite_g_row_end=ends,
                  all_word_placements_containing_g=len(all_g))
    return d

def main():
    pdf,Z,I,L,R=map(Path,sys.argv[1:6])
    for p,h in [(pdf,PROPOSED),(Z,ZL),(I,IT),(L,Z2),(R,RF)]:integrity(p,h)
    A=published(pdf,(39,39),'§9.2a — Raw EVA v2','§9.2b — Glyph-Resolved EVA v2',11)
    B=published(pdf,(52,53),'§10.3a — Raw EVA v2 — Folio f93r — All 32 Lines','§10.3b — Hebrew-Latin',32)
    assert A[8][-1]=='g' and B[29][-1]=='cthosg'
    result={}
    for name,file in [('ZL3b',Z),('IT2a',I),('ZL2b',L)]:
        W=read(file)
        result[name]={f:summary(src,f,W) for f,src in [('f45r',A),('f93r',B)]}
        result[name]['fixed_heldout']=count_held(W)
        result[name]['marker_context_controls']={str(n):W['f93r'][n][2][-1] for n in (4,8,12,16,29)}
        tokens=[t for face in W.values() for row in face.values() for t in row[2]]
        result[name]['postlock_corpus_context_not_a_test']=dict(
            p0_word_slots=len(tokens), unambiguous_ascii_terminal_g=sum(bool(re.fullmatch('[a-z]*g',t)) for t in tokens))
    Rcopy=read(R)
    result['RF_transcription_same_ink_diplomatic_context_only']={
       'f45r.8':Rcopy['f45r'][8][3].split('.')[-1],
       'f93r.29':Rcopy['f93r'][29][3].split('.')[-1],
    }
    result['author_comparison_only']=dict(sets_within_f93r=dups(B),
        f93r_1_to_21_exact_equal_author_f45r={n:[k for k,y in A.items() if x==y] for n,x in B.items() if n<22 and x in A.values()})
    print(json.dumps(result,ensure_ascii=False,indent=1))

if __name__=='__main__':
    main()

"""Independent audit for R57; emits glyph counts and brief anchors, not PDF text.
python -B independent.py INPUT_FOLDER frozen/results.json
"""
import hashlib,itertools,json,re,sys,zipfile
from collections import Counter
from fractions import Fraction
from pathlib import Path
import fitz

data=Path(sys.argv[1])
orig=json.loads(Path(sys.argv[2]).read_text())
pins={
'm47fixzl.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
'VT0e-n.txt':'e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426',
'RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',
'1006229.jpg':'dde619e85e35601b9206051389873f6cb092a17f04a8fcd02b32fe3961ea37ce',
'm57h.zip':'a6d0e23ff7077933c6cf8330b119fc3534eb26a2f578bd4a7c9621d36b47424b',
'm57sg.json':'74c562cd3e8542a0cb25ffdadbe5dd4b392f79cca497cb4681c7fd6f46852eee',
'm57sg1.jpg':'e3ba19237c0a558d39b403814ce81b66cf1a523118a785e9ae245edcb1e80768',
'm57cyc.png':'1c83f357b799fcb6af701634cf0660f73c6b88bebe6b663046fcdb00e87dfb23'}
for k,h in pins.items(): assert hashlib.sha256((data/k).read_bytes()).hexdigest()==h,k
with zipfile.ZipFile(data/'m57h.zip') as arch:
    published={}
    for k,h in orig['author'].items():
        match=[n for n in arch.namelist() if n.partition('/')[2]==k]
        assert len(match)==1
        b=arch.read(match[0]); assert hashlib.sha256(b).hexdigest()==h
        published[k]=fitz.open(stream=b,filetype='pdf')
    paper=next(published[k] for k in published if k.startswith('Paper_'))
    p32=' '.join(paper[31].get_text().split())
    assert 'ii (ij) Two degrees' in p32 and 'iii (iij) Three degrees' in p32

def blocks(page, y0,y1,x0=0,x1=612):
    L=sorted([b for b in paper[page-1].get_text('blocks')
              if y0<=b[1]<y1 and x0<=b[0]<x1],key=lambda b:(b[1],b[0]))
    return ' '.join(' '.join(b[4].split()) for b in L)

def degree_in(w, ending, isolated):
    temp=[]; k=0
    for letter in w+'!':
        if letter=='i': k+=1; continue
        if letter==ending:
            temp.append(k+1)
        elif isolated:
            temp.extend([1]*k)
        k=0
    return temp

side_spec={
'N':((73,100,300),(76,95,301),2,6),
'E':((73,350,665),(76,337,690),7,11),
'S':((74,100,300),(77,95,322),12,17),
'W':((74,330,620),(77,350,710),18,23)}
payload={}; src={}; ttable={}
for side, (p1, p2, f,l) in side_spec.items():
    text=blocks(*p1,x0=133,x1=261)
    labels=blocks(*p1,x0=264,x1=550)
    units=text.split()
    seq=list(itertools.chain(*(degree_in(t,'j',True) for t in units)))
    qseq=list(itertools.chain(*(degree_in(t,'j',False) for t in units)))
    kv={'One':1,'Two':2,'Three':3,'Four':4}
    stated=[kv[g] for g in re.findall(r'\b(One|Two|Three|Four) degrees?\b',labels)]
    assert seq==stated==orig['notation'][side]['degree_source']
    assert qseq==orig['notation'][side]['g1_j_values']
    prose=blocks(*p2)
    pairs=re.findall(r'([a-z0-9]+)\(([^()]*)\)',prose)
    a=''.join(units); b=''.join(x for x,y in pairs)
    assert re.sub(r'\([^)]*\)|\s+','',prose)==b
    if a==b: edit=[]
    else:
        edit=[(n,a[n]) for n in range(len(a)) if a[:n]+a[n+1:]==b]
        assert edit,(side,len(a),len(b))
    auth_to_b={}
    pos=0
    for x,y in pairs:
        auth_to_b[pos]=(x,y)
        pos+=len(x)
    exact_or=[]
    at=0
    for n,t in enumerate(units,1):
        if t=='or':
            q=at-(1 if edit and edit[0][0]<at else 0)
            assert auth_to_b[q]==('or','congealing')
            exact_or.append(n)
        at+=len(t)
    assert exact_or==orig['notation'][side]['g2_or_words_congealing']
    digit_gl=[(x.lower(),y.lower()) for x,y in pairs if 'j' in x]
    no_terminal=[x for x,y in pairs if 'j' not in x and 'degree' in y.lower()]
    ttable[side]=qseq
    src[side]=a
    payload[side]={
        'author_paper_stage1':p1[0],'author_paper_stage2':p2[0],'latin_units':len(units),'slashes_plus_one':1+labels.count('/'),
        'printed_degree_count':len(stated),'printed_degree_sequence_matches':seq==stated,
        'with_terminal_candidate_count':len(qseq),'i_without_j':len(seq)-len(qseq),
        'standalone_ii_without_j_word_positions':[i for i,w in enumerate(units,1) if re.search(r'ii(?![ij])',w)],
        'literal_single_char_removal_all_0based':edit,
        'stage2_j_segments':len(digit_gl),
        'j_segments_intensity_substring_count':sum(any(k in y for k in ('intensity','strong','moderate','weakly')) for x,y in digit_gl),
        'j_segments_degree_substring_count':sum('degree' in y for x,y in digit_gl),
        'degree_without_j_count':len(no_terminal),
        'or_whole_words':exact_or}
    if side in 'SW':
        iid=20 if side=='S' else 7
        assert units[iid-1]=='qobaij'
        loc=sum(map(len,units[:iid-1]))
        after=loc-(1 if edit and edit[0][0]<loc else 0)
        assert auth_to_b[after][0]=='qob'
        degree_index=sum(len(degree_in(t,'j',True)) for t in units[:iid-1])
        assert degree_in(units[iid-1],'j',True)==[2] and stated[degree_index]==2
        payload[side]['anchor']={'stage1_unit':iid,'stage1':units[iid-1],
               'stage2_second_gloss_glyphs':auth_to_b[after+3][0],
               'stage1_english_degree_ordinal':degree_index+1,'stage1_english_degree_value':stated[degree_index]}

hvt_coords=(
((2,1),(2,2),(3,1),(4,1),(4,2)),
((8,1),(9,1),(9,2),(11,1),(11,2)),
((12,1),(13,1),(14,1),(16,1),(16,2),(16,3),(17,1)),
((18,1),(19,1),(20,1),(21,1),(22,1)))
def raw_scan():
    def records(p):
        for row in p.read_text('latin-1').splitlines():
            header,sep,line=row.partition('>')
            if not sep or not header.startswith('<f85r2.') or not header.endswith('Pb'): continue
            f=int(header.split('.',1)[1].split(',')[0])
            clean=re.sub(r'<[^<>]*>','',line)
            runs=[]
            count=0
            for ch in clean:
                if ch=='i': count+=1; continue
                if ch=='n':runs.append(count+1)
                count=0
            yield f,runs
    out={}
    for name in list(pins)[:4]:
        rec=dict(records(data/name))
        assert sorted(rec)==list(range(2,24))
        ind={}; overall=0; denom=0; physical_misses=[]; adjusted=0
        for (s,(_,_,lo,hi)), coords in zip(side_spec.items(), hvt_coords):
            h=ttable[s]
            r=[((k,j),v) for k in range(lo,hi+1) for j,v in enumerate(rec[k],1)]
            hmap=dict(zip(coords,h,strict=True)); rmap=dict(r)
            assert len(rmap)==len(r) and set(hmap)<=set(rmap)
            n=sum(a==b for a,b in zip(h,(q for k,q in r)))
            overall+=n;denom+=max(len(h),len(r))
            a=sum(hmap.get(p)==v for p,v in r); adjusted+=a
            misses=[(p,hmap.get(p),v) for p,v in r if hmap.get(p)!=v]
            physical_misses.extend(misses)
            ind[s]={'hvt_terminal_candidates':len(h),'eva_terminal_candidates':len(r),
                    'strict_order_matches':n,'physical_order_matches_including_missing':a,
                    'nonmatching_drawn_line_positions':misses}
        assert overall==sum(v['unadjusted_positional_equal'] for k,v in orig['crosswalk'][name].items() if k in side_spec)
        assert denom==sum(v['unadjusted_denominator'] for k,v in orig['crosswalk'][name].items() if k in side_spec)
        out[name]={'strict_order_matches':overall,'physical_order_matches_including_missing':adjusted,
                'denominator':denom,'misses':physical_misses,'by_region':ind}
    return out

def case_alternatives():
    dirs=list(side_spec)
    def accum(groups):
        gold=tuple(groups)
        fams=('acef','obgr' if groups[-1]=='er' else 'obgy')
        early={s:tuple(next(c for c in src[s] if c in fam) for fam in fams) for s in dirs}
        frac={}
        for c,fam in itertools.chain(*([(c,fam) for c in fam] for fam in fams)):
            for s in dirs:
                frac[c,s]=Fraction(src[s].count(c),sum(src[s].count(k) for k in fam))
        def score(q):
            u=0;v=0
            for s,pair in zip(dirs,q):
                for j,c in enumerate(pair):
                    u+=c==early[s][j]
                    v+=all(frac[c,s]>frac[c,x] for x in dirs if x!=s)
            return (u,v)
        def rots(g):
            return [g[j:]+g[:j] for j in range(len(g))]
        classes={'all_24':list(itertools.permutations(gold)),'rotations_4':rots(gold),
                 'rotations_mirrors_8':rots(gold)+rots(gold[::-1])}
        val=score(gold); out={}
        for k,allocs in classes.items():
            cnt=Counter(score(p) for p in allocs)
            out[k]={'ge': [sum(n for s,n in cnt.items() if s[i]>=x) for i,x in enumerate(val)],
                    'score_histogram':sorted([[*q,v] for q,v in cnt.items()])}
        return {'first_and_concentration':val,'prefix':early,'second_family_symbol_occurrences':{s:src[s].count(fams[-1][-1]) for s in dirs},'permutation_classes':out}
    a=accum(('co','ab','fg','er'))
    assert a['permutation_classes']['all_24']['ge']==orig['quartet']['at_least_out_of_24']
    return {'stated_notation_r':a,'posthoc_prose_literal_y_not_adopted':accum(('co','ab','fg','ey'))}

result={'stages':payload,'transcriptions':raw_scan(),'quartet':case_alternatives()}
assert sum(v['latin_units'] for v in payload.values())==110
assert sum(v['printed_degree_count'] for v in payload.values())==27
assert sum(v['with_terminal_candidate_count'] for v in payload.values())==22
assert sum(v['j_segments_intensity_substring_count'] for v in payload.values())==7
assert sum(v['j_segments_degree_substring_count'] for v in payload.values())==0
print(json.dumps(result,indent=2,sort_keys=True))

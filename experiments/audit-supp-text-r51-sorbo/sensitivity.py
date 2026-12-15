#!/usr/bin/env python3
"""Independent R51 lexical and transcription sensitivity. Prints counts, not source passages."""
import csv
from itertools import product
from collections import defaultdict
from pathlib import Path
from hashlib import sha256
import json, re, sys, subprocess
from xml.etree import ElementTree as ET

PDF={'m51rx.pdf':'efbacb958c48346a8524586597ce2a07249b6c8ee5f9b7df67f422bfbb5aacde'}
EVA={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
     'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
     'ZL_ivtff_2b.txt':'c7ffff9e1f3ecbec174e234c04f056b2bec14f8d722726c456f108e2c7060db5',
     'RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
LAT={'anttei.xml':'4ec290f9acc534e0c6e4d1417655a8b6a2d2a0ee7255e5184b1cb1f735df9d41'}
HELD='f44r f44v f46r f46v f94r f94v f95r1 f95r2 f95v1 f95v2'.split()

def pdfraw(path, page1, page2, a,b):
    raw=subprocess.check_output(['pdftotext','-f',str(page1),'-l',str(page2),'-layout',str(path),'-'],text=True)
    body=raw.split(a,1)[1].split(b,1)[0]
    rows={}
    for t in body.splitlines():
        h=re.fullmatch(r'\s*L(\d+):\s*(.*)',t)
        if not h: continue
        k,text=int(h[1]),h[2].split('←')[0].split(' [')[0].strip()
        tokens=tuple(map(str.strip, text.split('·')))
        assert tokens and all(re.fullmatch(r'[a-z]+',x) for x in tokens),k
        assert k not in rows
        rows[k]=tokens
    return rows

def get_eva(path):
    pages=defaultdict(dict)
    for s in path.read_text(encoding='latin-1').splitlines():
        h=re.fullmatch(r'<(f[0-9]+[rv][0-9]*)\.(\d+),([+*=@])(P[\w0-9]+)>\s*(.*)',s)
        if not h: continue
        f,n,para,tag,line=h.groups(); n=int(n)
        assert n not in pages[f],(f,n)
        pages[f][n]=(tag,para,line)
    return pages

ALTS=re.compile(r'\[([^\[\]]*)\]')
TAG=re.compile(r'<[^<>]*>')
def pathstrings(raw,clean='structural'):
    if clean=='r51': x=TAG.sub('.',raw)
    else: x=TAG.sub(lambda m:'.' if m[0] in ('<->','<~>') else '',raw)
    x=x.replace('{','').replace('}','').strip()
    chunks=[]; prev=0
    for m in ALTS.finditer(x):
        chunks.extend(((x[prev:m.start()],),tuple(m[1].split(':')))); prev=m.end()
    chunks.append((x[prev:],))
    assert not re.search(r'[\[\]]',x) or len(chunks)>1, x
    return (''.join(p) for p in product(*chunks))

def choose(raw,mode='split',clean='structural'):
    for x in pathstrings(raw,clean):
        if mode=='split': yield tuple(t for t in re.split(r'[.,]+',x) if t)
        elif mode=='join': yield tuple(t for t in x.replace(',','').split('.') if t)
        elif mode=='flex':
            bs=x.split(',')
            for js in product(('', '.'),repeat=len(bs)-1):
                y=bs[0]+''.join(a+b for a,b in zip(js,bs[1:])); yield tuple(t for t in y.split('.') if t)
        else: raise ValueError(mode)

def terminal_slots(words): return sum(bool(re.fullmatch(r'[a-z]*g',w)) for w in words)

def held_data(eva,include):
    cells={}
    for f in HELD:
        data={'lines':0,'first_path_slots_commas_split':0,'first_path_slots_commas_joined':0,
              'first_path_terminal_g':0,'any_alpha_g_suffix_flexible':[], 'non_P0_loci_counted':[]}
        for n,(typ,_,raw) in eva[f].items():
            if typ!='P0' and not include: continue
            a=next(choose(raw)); b=next(choose(raw,mode='join'))
            data['lines']+=1
            data['first_path_slots_commas_split']+=len(a)
            data['first_path_slots_commas_joined']+=len(b)
            data['first_path_terminal_g']+=terminal_slots(a)
            if typ!='P0': data['non_P0_loci_counted'].append([n,typ])
            if any(terminal_slots(w) for w in choose(raw,'flex')):
                data['any_alpha_g_suffix_flexible'].append(n)
        cells[f]=data
    sums={k:sum(d[k] for d in cells.values()) for k in ['lines','first_path_slots_commas_split','first_path_slots_commas_joined','first_path_terminal_g']}
    sums['rows_with_possible_ascii_terminal_g']=sum(len(d['any_alpha_g_suffix_flexible']) for d in cells.values())
    return dict(summary=sums,by_face=cells)

def eval_eva(eva,published):
    out={}
    for f,A in published.items():
        B={n:x for n,(typ,_,x) in eva[f].items() if typ=='P0'}
        P=[n for n,t in A.items() if t==next(choose(B[n],clean='r51'))]
        exact={n:[m for m,raw in B.items() if t in set(choose(raw,'flex'))] for n,t in A.items()}
        compact={n:[m for m,raw in B.items() if ''.join(t) in {''.join(y) for y in choose(raw,'join')}]
                 for n,t in A.items()}
        peer_face=next(q for q in published if q!=f)
        peer={n:x for n,(typ,_,x) in eva[peer_face].items() if typ=='P0'}
        q={n:[m for m,raw in peer.items() if t==next(choose(raw,clean='r51'))]
           for n,t in A.items()}
        here=8 if f=='f45r' else 29
        out[f]={'source_rows':len(A),'native_P0_rows':len(B),'same_number_r51_path':P,
                'own_face_any_variant_flexible_space_hits':{n:m for n,m in exact.items() if m},
                'own_face_any_variant_drop_all_word_spaces_hits':{n:m for n,m in compact.items() if m},
                'other_face_first_choice_exact':{n:m for n,m in q.items() if m},
                'target_word_end':list(dict.fromkeys(a[-1] for a in choose(B[here],'join'))),
                'target_tail_split_variant':list(dict.fromkeys(tuple(a[-2:]) for a in choose(B[here],'split'))),
                'other_face_first_choice_distinct_native_rows':sorted({m for ns in q.values() for m in ns})}
        assert all(next(choose(raw)) in set(choose(raw,'flex')) for raw in B.values())
    out['held_P0']=held_data(eva,False)
    out['held_any_P_subtype']=held_data(eva,True)
    return out

NAMES=set('helenium helenii heleni elenium elenii eleni ellenium ellenii elleni enula enule enulae inula inule inulae'.split())
ROOTFORMS=set('grana grani granum granis granorum'.split())
LANGUAGE_ROOT='[Middelnederlandsche en Latijnsche tekst van het Antidotarium]'
END_MARK='[U, Y, Z]'
SKIP={'note','interp','interpGrp','pb'}

def strip_notes(x,sep=''):
    y=x.text or ''
    for a in x:
        y+=(sep if a.tag in SKIP else strip_notes(a,sep))
        y+=a.tail or ''
    return y

def lexemes(xml,separator):
    E=ET.parse(xml).find('./text/body')
    selected=False
    A=[]
    for chapter in E.findall('div'):
        name=''.join(chapter.find('head').itertext()).strip()
        if name==LANGUAGE_ROOT:selected=True
        if not selected:continue
        for b in chapter.findall('div'):
            if b.get('lang')!='la':continue
            text=re.sub(r'(?<=\w)-\n(?=\w)','',strip_notes(b,separator))
            A.append(re.findall(r'[a-z]+',text.lower(),flags=re.ASCII))
        if name==END_MARK:break
    assert len(A)==199
    targets={w:sum(row.count(w) for row in A) for w in sorted(NAMES)}
    # Retrospective scope sensitivity: does not give past grammar or infer procedure/quantity.
    near={f'{delta}:{a}->{b}':sum(sum(w==a and 0<=i+delta<len(row) and row[i+delta]==b
                for i,w in enumerate(row)) for row in A)
        for delta in (-4,-3,-2,-1,1,2,3,4) for a in sorted(ROOTFORMS) for b in sorted(NAMES) if targets[b]}
    return {'sections':len(A),'ascii_tokens':sum(map(len,A)),
            'grana':sum(r.count('grana') for r in A),'name_counts':{t:n for t,n in targets.items() if n},
            'exact_grana_to_target_post':sum(v for k,v in near.items() if k.startswith('1:grana->')),
            'token_offsets_any_count_form_nonzeros':{k:v for k,v in near.items() if v},
            'offset_sign_negative_means_name_occurs_first':True}

def main():
    args=list(map(Path,sys.argv[1:])); assert len(args)==6
    for p,(n,h) in zip(args, list(PDF.items())+list(EVA.items())+list(LAT.items())):
        assert sha256(p.read_bytes()).hexdigest()==h,(n,p)
    A=pdfraw(args[0],39,39,'§9.2a — Raw EVA v2','§9.2b — Glyph-Resolved EVA v2')
    B=pdfraw(args[0],52,53,'§10.3a — Raw EVA v2 — Folio f93r — All 32 Lines','§10.3b — Hebrew-Latin')
    assert list(A)==list(range(1,12)) and list(B)==list(range(1,33))
    map20={b:[a for a,t in A.items() if s==t] for b,s in B.items() if b<=21 and s in A.values()}
    out={'own_edition_additional_checks':{
        'row_tokens_in_displayed_raw_sections':[sum(map(len,A.values())),sum(map(len,B.values()))],
        'first21_f93r_published_rows_equal_f45r_published':map20,
        'distinct_published_f45r_rows_reused':sorted({a for v in map20.values() for a in v}),
        'anchor_last_token_printed':[A[8][-1],B[29][-1]]},
        'eva':{n:eval_eva(get_eva(p),{'f45r':A,'f93r':B}) for n,p in zip(EVA,args[1:5])},
        'lexical_scope':{'remove_excluded_nodes':lexemes(args[5],''),'replace_excluded_nodes_by_space':lexemes(args[5],' ')}}
    print(json.dumps(out,ensure_ascii=False,indent=1))
if __name__=='__main__':main()

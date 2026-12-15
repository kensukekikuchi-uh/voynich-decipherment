#!/usr/bin/env python3
"""Independent check of the two local examples. Outputs only positions/counts/hashes.
args: full PDF, ZL3b, IT2a, pinned Wiki anchor, pinned Sun anchor, optional short lines JSON.
Short JSON: strings {forum_zh, forum_eva} from the indexed author post, not bundled.
"""
from collections import Counter
from itertools import groupby
from pathlib import Path
import csv, hashlib, json, re, sys
import fitz
import numpy as np

ROOT=Path(__file__).parent
p,z,it,w,s,*extra=map(Path,sys.argv[1:])
expected_file={
 'full.pdf':'0bc5c02e427307514eaa049f7f264869ae85f20827eb719fbc847ddac5fa5160',
 'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'wiki-sbj-anchor.txt':'8bf7867c8d90eaeaf4524d608d20344b1fd34394b5c7a25bae308928037233f9',
 'wiki-sun-anchor.txt':'2dd02c54f8de057df5776bd04ff39e4ba35d8d155f89e8d7d34ab1a0d9feb874',
}
for f in (p,z,it,w,s):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==expected_file[f.name]
forms=('daiin','dair','laiin')

def positions(t,k):
    return [j for j in range(len(t)) if t.startswith(k,j)]

def chars(t):
    return ''.join(c for c in t if '\u3400'<=c<='\u9fff' or '\uf900'<=c<='\ufaff')

def han_summary(t):
    a=chars(t)
    return {'chars': len(a),'offsets': {k:positions(a,k) for k in ('主','主治','主杀','主殺','主下')}}

def clean(raw,comma):
    x=re.sub(r'<->|<~>','.',raw)
    x=re.sub(r'<[^>]*>','',x)
    x=re.sub(r'\[[^\]]*\]|@\d+;','?',x)
    x=x.replace('{','').replace('}','').replace(',', '.' if comma else '').lower()
    assert re.fullmatch(r'[a-z.?]+',x)
    return [t for t in x.split('.') if t]

def vmsline(path, fol, lo, hi):
    d={}
    for line in path.read_text('latin1').splitlines():
        a=re.fullmatch(rf'<{fol}\.(\d+),[+*]P0>\s*(.*)',line)
        # IVT layout indicator can be a continuation or paragraph marker.
        if not a: a=re.fullmatch(rf'<{fol}\.(\d+),.P0>\s*(.*)',line)
        if a and lo<=int(a[1])<=hi:
            assert int(a[1]) not in d
            d[int(a[1])]=a[2]
    assert set(d)==set(range(lo,hi+1))
    return d

def token_hits(d,comma):
    ret={'words':0,'hits':{k:[] for k in forms},'cross_physical_line':{k:0 for k in forms}}
    run=''; rowend=[]
    for l,raw in sorted(d.items()):
        words=clean(raw,comma)
        ret['words']+=len(words)
        line=''.join(words); st=0; spans=[]
        for i,t in enumerate(words,1):
            spans.append((i,st,st+len(t))); st+=len(t)
        for k in forms:
            for j in positions(line,k):
                i,lo,hi=next(span for span in spans if span[1]<=j<span[2]); end=j+len(k)
                ret['hits'][k].append({'line':l,'word':i,'offset_in_word':j-lo,
                    'kind':'cross-word' if end>hi else 'whole-word' if (j,end)==(lo,hi) else 'within-longer-word'})
        run+=line;rowend.append(len(run))
    for k in forms:
        ret['cross_physical_line'][k]=sum(any(j<e<j+len(k) for e in rowend) for j in positions(run,k))
    return ret

pdf=fitz.open(p)
# Independent extraction by fixed figure bounds and font rather than plain-text line shape.
sp=[q for b in pdf[7].get_text('dict')['blocks'] for l in b.get('lines',[]) for q in l['spans'] if 75<=q['bbox'][1]<=430]
ev=''.join(x['text'] for x in sp if x['font']=='F58').lower()
han=''.join(x['text'] for x in sp if x['font'].startswith('gkaiu'))
assert len(ev)==361

fig=[]
# Detect independent centers by median x of columns with at least 3 saturated pixels;
# even the connecting red line does not meet vertical occupancy outside a dot.
for img in pdf[6].get_images(full=True):
    pix=fitz.Pixmap(pdf,img[0]); assert (pix.width,pix.height,pix.n)==(1100,70,3)
    raw=np.frombuffer(pix.samples,dtype=np.uint8).reshape(70,1100,3).astype(np.int16)
    cols=np.nonzero((np.ptp(raw[14:32],axis=2)>100).sum(axis=0)>=3)[0]
    gs=[list(g) for _,g in groupby(enumerate(cols),key=lambda n:n[1]-n[0])]
    cent=[float(np.median([v for _,v in g])) for g in gs if len(g)>=2]
    fig.append(cent)

def align(a,b,shift,tol):
    # With two sorted lists and fixed common shift/tolerance, matching the earliest
    # admissible pair maximizes count; unlike original, do not optimize L1 at ties.
    i=j=0; pairs=[]
    a=[x+shift for x in a]
    while i<len(a) and j<len(b):
        d=a[i]-b[j]
        if d < -tol-1e-12: i+=1
        elif d > tol+1e-12: j+=1
        else: pairs.append([i,j]);i+=1;j+=1
    return len(pairs)

def axis(a): return [(x-38)/407.5 for x in a]

def bounds(h): return max(abs(i/36.97-j) for i,j in zip(han_summary(h)['offsets']['主'],axis(fig[0]),strict=True))

summary={
 'figure6_centers':[list(x) for x in fig],
 'figure6_fixed_counts':{str(shift):[align(axis(x),axis(fig[0]),shift,.08)for x in fig[1:]] for shift in (0,.15)},
 'figure7_han':han_summary(han),
 'figure7_EVA':{'length':len(ev),'offsets':{k:positions(ev,k)for k in forms}},
 'wiki':han_summary(w.read_text()),'sun':han_summary(s.read_text()),
 'max_abs_wiki_han_plot_residual':round(bounds(w.read_text()),6),
 'max_abs_figure7_han_plot_residual':round(bounds(han),6),
 'f105v_views':{g:{k:token_hits(vmsline(j,'f105v',32,38),comma) for k,comma in [('joined_comma',False),('split_comma',True)]} for g,j in [('ZL3b',z),('IT2a',it)]},
 'f112v_original_marker_membership':{g:{
   i:{'has_start':raw.startswith('<%>'),'ends':raw.endswith('<$>'),'result':token_hits({i:raw},False)}for i,raw in vmsline(j,'f112v',34,35).items()}for g,j in [('ZL3b',z),('IT2a',it)]},
 'ratio_in_printed_section3.4':{'chinese_characters_per_voynich_word':round(36.97/33.95,6),'voynich_words_per_chinese_character':round(33.95/36.97,6)},
}
if extra:
    fo=json.loads(extra[0].read_text(encoding='utf-8'))
    han_short=chars(fo['forum_zh'])
    groups=fo['forum_eva'].strip().lower().split('.')
    assert all(w.isascii() and w.isalpha() for w in groups)
    ev_short=''.join(groups)
    assert len(han_short)==8 and len(groups)==6
    summary['second_pair_author_index']={
        'han_literal':han_summary(han_short),'han_normalized_sha256':hashlib.sha256(han_short.encode()).hexdigest(),
        'voynich_chars':len(ev_short),'voynich_words':len(groups),
        'voynich_normalized_sha256':hashlib.sha256('.'.join(groups).encode()).hexdigest(),
        'voynich_exact_marker_words':{k:groups.count(k)for k in forms},
        'voynich_marker_substrings':{k:len(positions(ev_short,k))for k in forms},
        'no_align_under_any_normalization_or_shift_given_empty_fixed_marker_set':not any(positions(ev_short,k)for k in forms),
        'near_match_not_in_locked_list':{'dain_substrings':len(positions(ev_short,'dain'))},
    }
print(json.dumps(summary,ensure_ascii=False,indent=2,sort_keys=True))

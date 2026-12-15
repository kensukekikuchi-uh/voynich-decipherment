#!/usr/bin/env python3
"""Independent print reconstruction and bounded sensitivity checks; no decoding."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import subprocess
import unicodedata
import xml.etree.ElementTree as ET

import fitz
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

# Identical scope to the frozen experiment; rank sensitivity below is a post-hoc check.
REGISTRY = {
    'khojki': ('NotoSansKhojki-Regular.ttf',0x11200,0x1124f),
    'khojki_serif': ('NotoSerifKhojki-Regular.ttf',0x11200,0x1124f),
    'gujarati': ('NotoSansGujarati-Regular.ttf',0x0a80,0x0aff),
    'modi': ('NotoSansModi-Regular.ttf',0x11600,0x1165f),
    'takri': ('NotoSansTakri-Regular.ttf',0x11680,0x116cf),
    'devanagari': ('NotoSansDevanagari-Regular.ttf',0x0900,0x097f),
    'gurmukhi': ('NotoSansGurmukhi-Regular.ttf',0x0a00,0x0a7f),
    'armenian': ('NotoSansArmenian-Regular.ttf',0x0561,0x0587),
    'georgian': ('NotoSansGeorgian-Regular.ttf',0x10d0,0x10ff),
    'coptic': ('NotoSansCoptic-Regular.ttf',0x2c80,0x2cff),
    'latin': ('NotoSans-Regular.ttf',0x61,0x79),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def contents(pdf, pg):
    b = subprocess.check_output(['pdftotext', '-f', str(pg), '-l', str(pg),
                                '-bbox', str(pdf), '-'])
    for tag in ET.fromstring(b).iter():
        if tag.tag.rsplit('}',1)[-1] != 'word':
            continue
        a=tag.attrib
        x, w, y, h=(float(a[k]) for k in ('xMin','xMax','yMin','yMax'))
        yield (x+w)/2,(y+h)/2,tag.text


def print_grid(words, box):
    x0,y0,x1,y1=box
    occupied=defaultdict(list)
    for x,y,s in words:
        if x0<x<x1 and y0<y<y1 and s and re.fullmatch('[0-9]+', s):
            occupied[round(y,1)].append((x,int(s)))
    assert len(occupied)==25 and all(len(row)==25 for row in occupied.values()),[(k,len(v)) for k,v in occupied.items()]
    rows=[sorted(occupied[y]) for y in sorted(occupied)]
    # Digits may have different widths, but their centers must grid-align.
    assert all(max(xs)-min(xs)<1.3 for xs in zip(*[[x for x,_ in row] for row in rows]))
    return np.array([[n for x,n in row] for row in rows])


def decoded_axes(doc, pg):
    page=doc[pg-1]
    images=page.get_image_info(xrefs=True)
    x0, x1, y0, y1 = (322,530,310,316) if pg==3 else (79,272,64,70)
    cols=sorted((q for q in images if x0<q['bbox'][0]<x1 and 270<q['bbox'][1]<274),key=lambda q:q['bbox'][0])
    rows=sorted((q for q in images if y0<q['bbox'][0]<y1 and 67<q['bbox'][1]<260),key=lambda q:q['bbox'][1])
    out=[]
    for axis in rows,cols:
        assert len(axis)==25
        obs=[]
        for q in axis:
            xx=q['xref']
            assert doc.xref_get_key(xx,'SMask')[1]=='null'
            pix=fitz.Pixmap(doc,xx)
            assert (pix.width,pix.height)==(360,360) and pix.n in (1,3) and not pix.alpha
            rgb=np.frombuffer(pix.samples,np.uint8).reshape(360,360,pix.n)
            rgb=np.broadcast_to(rgb,(360,360,3)).copy()
            g=np.array(Image.fromarray(rgb).convert('L')) < 128
            obs.append((xx,sha256(rgb.tobytes()).hexdigest(), bool(np.all(rgb==255)),int(g.sum()),g))
        out.append(obs)
    return out


def matching(edges):
    """Small independent augmenting-path maximum cardinality, zeros not default edges."""
    held={}
    def place(r,seen):
        for c in np.flatnonzero(edges[r]):
            c=int(c)
            if c in seen:
                continue
            seen.add(c)
            if c not in held or place(held[c],seen):
                held[c]=r
                return True
        return False
    return sum(1 for r in range(edges.shape[0]) if place(r,set()))


def grid_audit(g,good,whites):
    maxes=np.max(g,axis=1,keepdims=True)
    tops=g==maxes
    positive=tops & (g>0)
    g_use=g[:,good]
    remax=(g_use==g_use.max(axis=1,keepdims=True)) & (g_use>0)
    return dict(
        zeros=int((g==0).sum()), n=int(g.size),
        positive_min=int(g[g>0].min()),positive_max=int(g.max()),
        fully_zero_rows=(np.flatnonzero(maxes[:,0]==0)+1).tolist(),
        all_drawn_zero_or_positive_best=matching(tops),
        positive_printed_best=matching(positive),
        positive_printed_best_usable=matching(positive[:,good]),
        positive_best_recomputed_in_usable=matching(remax),
        no_remaining_printed_positive_top=(np.flatnonzero(~positive[:,good].any(axis=1))+1).tolist(),
        sparse_or_white_only_printed_best=(np.flatnonzero(~tops[:,good].any(axis=1))+1).tolist(),
        any_sparse_or_white_printed_best=int(tops[:,~good].any(axis=1).sum()),
        white_max=max(int(g[:,j].max()) for j in whites),
    )


def font_masks(path, symbols):
    F=ImageFont.truetype(str(path),192)
    out=[]
    for ch in symbols:
        # textbbox and painting on a tight-padded mask use independent routines.
        work=Image.new('L',(500,500))
        pen=ImageDraw.Draw(work)
        l,t,r,b=pen.textbbox((0,0),ch,font=F)
        pen.text((10-l,10-t),ch,font=F,fill=255)
        out.append(np.array(work)[10:10+b-t,10:10+r-l]>=128)
        assert out[-1].any()
    return out


def normalize(mask,fit):
    y,x=np.nonzero(mask)
    tile=mask[y.min():y.max()+1,x.min():x.max()+1]
    h,w=tile.shape
    tw,th=(max(1,round(48*w/max(h,w))),max(1,round(48*h/max(h,w)))) if fit else (48,48)
    content=np.array(Image.fromarray(np.uint8(tile)*255).resize((tw,th),Image.Resampling.BILINEAR))>=128
    y0,x0=(64-th)//2,(64-tw)//2
    return np.pad(content,((y0,64-th-y0),(x0,64-tw-x0))).reshape(-1)


def matrix(query,group,cos):
    a=np.array(query,np.float64)
    b=np.array(group,np.float64)
    cross=np.einsum('ik,jk->ij',a,b)
    row=a.sum(1)[:,None]; col=b.sum(1)
    return 1-cross/np.sqrt(row*col) if cos else (row+col-2*cross)/4096


def avg(M,choice):
    return round(float(M[:,choice].min(axis=1).mean()),8)


def rank(result,target):
    return 1+sorted(result,key=lambda k:(result[k],k)).index(target)


def controls(eva, font_dir, axes, usable):
    glyphs=font_masks(eva,'acdefiklmnopqrsty')
    subsets={}
    masks={}
    draw=random.Random(20201207)
    n=128
    for key,(fname,lo,hi) in REGISTRY.items():
        font=font_dir/fname
        with TTFont(font) as tf:
            cm=tf.getBestCmap()
        letters=[chr(k) for k in range(lo,hi+1) if k in cm and unicodedata.category(chr(k)) in {'Lo','Lu','Ll'}][:25]
        assert len(letters)==25
        masks[key]=font_masks(font,letters)
        subsets[key]=[draw.sample(range(25),16) for _ in range(n)]
    res={}
    query, ref_pub=(np.array([a[-1] for a in ax]) for ax in axes)
    ref_pub=ref_pub[usable]
    for fit,form in ((True,'fit'),(False,'stretch')):
        Q=[normalize(q,fit) for q in query]
        P=[normalize(q,fit) for q in ref_pub]
        E=[normalize(q,fit) for q in glyphs]
        pool={k:[normalize(q,fit) for q in group] for k,group in masks.items()}
        for cos,metric in ((True,'cos'),(False,'mismatch')):
            vals={k:matrix(Q,r,cos) for k,r in pool.items()}
            design={k:matrix(E,r,cos) for k,r in pool.items()}
            pub=avg(matrix(Q,P,cos), list(range(16)))
            exact=matrix(E,E,cos)
            competitors={k:avg(v,list(range(16))) for k,v in vals.items()}
            hits=[rank({**{k:avg(v,subsets[k][j]) for k,v in vals.items()},'printed_khoji':pub},
                       'printed_khoji') for j in range(n)]
            res[form+'_'+metric]={
                'printed_rank_first16':rank({**competitors,'printed_khoji':pub},'printed_khoji'),
                'printed_d':pub,
                'best_modern_first16':min((v,k) for k,v in competitors.items()),
                'khojki_sans_rank_first25_eva':rank({k:avg(v,list(range(25))) for k,v in design.items()},'khojki'),
                'khojki_sans_rank_first25_printed':rank({k:avg(v,list(range(25))) for k,v in vals.items()},'khojki'),
                'printed_rank_random16_hist':dict(sorted(Counter(hits).items())),
                'same_design_unique_self':int(np.sum((exact<=1e-10).sum(axis=1)==1)),
            }
    return dict(draws=n,seed=20201207,sampling='16 of first 25 Unicode letters, separately for each of 11 fonts; same sample for all four settings; always the same 16 printed glyphs', results=res)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('pdf',type=Path); p.add_argument('eva',type=Path); p.add_argument('fonts',type=Path)
    p.add_argument('frozen_results',type=Path)
    arg=p.parse_args(); original=json.loads(arg.frozen_results.read_text())
    assert digest(arg.pdf)==original['files']['pdf'] and digest(arg.eva)==original['files']['eva']
    for fname,lo,hi in REGISTRY.values():
        assert digest(arg.fonts/fname)==original['files']['dir/'+fname]
    out={}
    with fitz.open(arg.pdf) as doc:
        a3,a4=(decoded_axes(doc,i) for i in (3,4))
        out['pdf_axes']={
            'unequal_decoded_rgb_positions':[[i+1 for i,(x,y) in enumerate(zip(A,B)) if x[1]!=y[1]] for A,B in zip(a3,a4)],
            'unequal_xref_positions':[[i+1 for i,(x,y) in enumerate(zip(A,B)) if x[0]!=y[0]] for A,B in zip(a3,a4)],
        }
        white=[i for i,a in enumerate(a3[1]) if a[2]]
        thin=[i for i,a in enumerate(a3[1]) if not a[2] and a[3]<1296]
        good=[i for i in range(25) if i not in white+thin]
        good_mask=np.isin(np.arange(25),good)
        out['pdf_axes'].update(white_khoji_positions=[i+1 for i in white],
                               white_distinct_decoded_rgb=len({a3[1][i][1] for i in white}),
                               small_marks_dark_pixels={i+1:a3[1][i][3] for i in thin})
        for i,rect in ((3,(322,62,536,271)),(4,(79,62,293,271))):
            g=print_grid(list(contents(arg.pdf,i)),rect)
            assert g.tolist()==original[f'Fig{i}_grid']
            out[f'fig{i}']=grid_audit(g,good_mask,white)
            out[f'fig{i}']['grid_values_equal_frozen']=g.size
        g=print_grid(list(contents(arg.pdf,5)),(322,70,530,271))
        out['fig6']=dict(diagonal_min=int(g.diagonal().min()),diagonal_max=int(g.diagonal().max()),
                         symmetric=bool((g==g.T).all()), strict_diagonal_max=int(sum(g[r,r]>np.delete(g[r],r).max() for r in range(25))),
                         positive_offdiag_cells=int(np.count_nonzero(g)-np.count_nonzero(g.diagonal())))
        out['sensitivity']=controls(arg.eva,arg.fonts,a3,good)
    print(json.dumps(out,sort_keys=True,indent=2))


if __name__=='__main__':
    main()

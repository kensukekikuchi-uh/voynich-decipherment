#!/usr/bin/env python3
"""Reproducible non-author checks of R75 exact-token counts and local image provenance."""
import argparse, csv, json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import re
from PIL import Image
import numpy as np

ap=argparse.ArgumentParser()
ap.add_argument('frozen',type=Path); ap.add_argument('source',type=Path); ap.add_argument('root',type=Path)
ap.add_argument('old_douce',type=Path); ap.add_argument('yale_f2r_full',type=Path)
ap.add_argument('poppler_png',type=Path); ap.add_argument('output_dir',type=Path)
a=ap.parse_args()
a.output_dir.mkdir(parents=True,exist_ok=True)
def out(name, headings, rows):
    with (a.output_dir/name).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n');w.writerow(headings);w.writerows(rows)

iv={'ZL3b-n.txt': a.root/'ZL3b-n.txt',
    'IT2a-n.txt': a.root/'calendar'/'IT2a-n.txt',
    'RF1b-er.txt': a.root/'calendar'/'RF1b-er.txt'}
items=[]
with (a.frozen/'INPUTS.tsv').open() as f:
    for row in csv.DictReader(f,delimiter='\t'):
        n=row['id']
        p=iv.get(n, a.old_douce if n=='d144-15.jpg' else a.source/n)
        assert p.is_file(),n
        digest=sha256(p.read_bytes()).hexdigest()
        assert digest==row['sha256'] and p.stat().st_size==int(row['size']),n
        items.append((n,digest,p.stat().st_size,'matches'))
out('input-verification.tsv',['id','sha256','bytes','result'],items)

basic=set('abcdefghijklmnopqrstuvwxyz')
variants={f'd{v}{"i"*n}ny' for v in 'ao' for n in range(1,4)}
masked={'ckh','cth','cph','cfh','eee','ee','ch','sh'}
doc_locator=re.compile(r'^<([a-zA-Z][a-zA-Z0-9]*)>')
inline=re.compile(r'<[^>]*>')
def compound_tokens(w):
    i=0; cc=[]
    while i<len(w):
        p=w[i:i+3];q=w[i:i+2]
        if len(p)==3 and p in masked: take=p
        elif len(q)==2 and q in masked: take=q
        else: take=w[i]
        cc.append(take);i+=len(take)
    return cc

def inspect(path, split_weak):
    sectors={}
    counts=Counter()
    rows=[]
    glyph3=defaultdict(list)
    for ln in path.read_text(encoding='utf-8-sig').splitlines():
        if not ln.startswith('<') or '>' not in ln: continue
        descriptor,text=ln[1:].split('>',1)
        if ',' not in descriptor:
            if doc_locator.match(ln) and (m:=re.search(r'\$I=([A-Z])(?=\s|>)',text)): sectors[descriptor]=m[1]
            continue
        place,code=descriptor.split(',',1)
        if '.' not in place: continue
        fol,num=place.split('.',1)
        row_class=code[1] if len(code)>1 else '_'
        hs=(sectors.get(fol)=='H')
        censuses=['all']+(['herbal-all'] if hs else [])+(['herbal-P'] if hs and row_class=='P' else [])
        cleaned=inline.sub('',text.replace('<->','|').replace('<~>','|'))
        cleaned=cleaned.replace(',','.' if split_weak else '')
        for bi, block in enumerate(cleaned.split('|'),1):
            tt=block.replace('.',' ').split()
            for j,w in enumerate(tt,1):
                if not (w and set(w)<=basic): continue
                for c in censuses:
                    counts[c]+=1
                    if w=='daiiny': counts[f'{c}:exact']+=1
                if w in variants or (j<len(tt) and (w+'y') in variants and tt[j]=='y'):
                    rows.append((place,row_class,'H' if hs else '-',bi,j,w,'one' if w in variants else 'split'))
                if fol=='f89v2':
                    ct=compound_tokens(w)
                    if len(w)==len(set(w))==3: glyph3[(row_class,'plain')].append(w)
                    if len(ct)==len(set(ct))==3: glyph3[(row_class,'grouped')].append(w)
    return counts,rows,glyph3

orig=json.loads((a.frozen/'COUNTS.json').read_text())
cnt=[]; hs=[]; pts=[]
for v,path in iv.items():
    for split in (True,False):
        c,h,g=inspect(path,split)
        q=orig[v]['groups']
        if split:
            for aw,ow in [('all','all'),('herbal-all','herbal'),('herbal-P','herbal:P')]:
                assert c[aw]==q[ow]['strict'],(v,aw,c[aw],q[ow]['strict'])
                assert c[aw+':exact']==q[ow]['candidates'].get('daiiny',0),(v,aw)
            for k in ('P','L'):
                for typ,t in [('plain','plain_tri'),('grouped','compound_tri')]:
                    ref=q.get('f89v2:'+k,{})
                    assert len(g[(k,typ)])==ref.get(t+'_occ',0)
                    assert len(set(g[(k,typ)]))==ref.get(t+'_types',0)
        cnt.append([v,int(split),c['all'],c['herbal-all'],c['herbal-P'],c['all:exact'],c['herbal-all:exact'],c['herbal-P:exact'],len(g[('P','plain')]),len(set(g[('P','plain')])),len(g[('P','grouped')]),len(set(g[('P','grouped')])),len(g[('L','plain')]),len(g[('L','grouped')])])
        for row in h: hs.append((v,int(split),*row))
out('independent-counts.tsv',['version','split_written_weak_comma','all_tokens','herbal_tokens','herbalP_tokens','all_exact','herbal_exact','herbalP_exact','f89v2_P_plain','f89v2_P_plain_types','f89v2_P_grouped','f89v2_P_grouped_types','f89v2_L_plain','f89v2_L_grouped'],cnt)
out('independent-positions.tsv',['version','split_written_weak_comma','locus','locus_class','herbal','figure_segment','position_in_segment','first_token','boundary'],hs)

PDFImage=Image.open(a.source/'author-xref1011.png').convert('RGB')
pop=Image.open(a.poppler_png).convert('RGB')
pp=np.array(PDFImage,dtype='int16'); qp=np.array(pop,dtype='int16')
assert PDFImage.size==pop.size==(84,34)
assert np.array_equal(pp,qp)
full=Image.open(a.yale_f2r_full).convert('RGB')
region=Image.open(a.source/'check-f2r.7.jpg').convert('RGB')
xy=(706,959,966,1072)
x=np.array(full.crop(xy),dtype='int16');y=np.array(region,dtype='int16')
err=np.abs(x-y); pix=np.mean(err,axis=2)
lr=[]
for dx,dy in [(0,0),(-6,0),(6,0),(0,-6),(0,6)]:
    xx=np.array(full.crop((xy[0]+dx,xy[1]+dy,xy[2]+dx,xy[3]+dy)),dtype='int16')
    e=np.abs(xx-y)
    lr.append((dx,dy,float(np.mean(e)),float(np.mean(np.mean(e,axis=2)<=3)),float(np.mean(np.mean(e,axis=2)<=12))))
assert lr[0][2]==min(w[2] for w in lr)
out('yale-crop-pixel-control.tsv',['offset_x','offset_y','mean_absolute_rgb_error','fraction_pixels_mean_error_le_3','fraction_pixels_mean_error_le_12'],lr)
out('image-inputs.tsv',['name','sha256','value'],[
 ('poppler_xref1011',sha256(a.poppler_png.read_bytes()).hexdigest(),'84x34 RGB pixel-identical independent extraction'),
 ('Yale_1006078_full',sha256(a.yale_f2r_full.read_bytes()).hexdigest(),str(full.size)),
 ('Yale_f2r.7_region',sha256((a.source/'check-f2r.7.jpg').read_bytes()).hexdigest(),str(region.size)+' expected offset 706,959')])

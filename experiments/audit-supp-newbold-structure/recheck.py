#!/usr/bin/env python3
"""Independent numeric recheck: exact fixed inputs, image-layer metadata, qualified connected pixels, and actual test denominators. Not a glyph recognizer."""
import argparse
import csv
import hashlib
from itertools import combinations
import json
from pathlib import Path
import re
import subprocess

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

MANIFEST = 'abba5289788d8eac4fb25205ace3c27c827a77372c109a51af00794ec00e382e'
INPUT_SHA = dict(book='69e9f37fbafe3b76c96bae9fba5b6c459f639e97824f7f9bb9e9cf4504a9c891',
                 a='4b0f31d1e08b8f026886aa599232b7dfcd33417b1eef43a44e619c3ebd21faa5',
                 v='06d33798cd4f901771b9869078d3f29f7e7ef5a490a9abc6dd09f3a3adec867f',
                 b='0f2e8691a66f255159b28f3fc2984633016f96c30c6d4d89cff6396708e5bb17')
PLATES = {119: 'X', 151: 'XIII A/B', 159: 'XV', 166: 'XVII A', 179: 'XXI'}
PAPER = ('AC-field', 'BC-field')
CONTROLS = ('AC-ray', *PAPER, 'BC-mark')

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def check(original, listing):
    rows = (original / listing).read_text().splitlines()
    for row in rows:
        h, p = row.split(maxsplit=1)
        assert digest(original / p) == h, (listing,p)
    return len(rows)


def tabulate(path):
    with path.open() as f:
        return list(csv.DictReader(f, delimiter='\t'))


def plateinfo(book):
    q = subprocess.check_output(['pdfimages','-f','119','-l','179','-list',book],text=True)
    out = {}
    for row in q.splitlines()[2:]:
        c = row.split()
        n = int(c[0])
        if n in PLATES and c[2]=='image':
            area = int(c[3])*int(c[4])
            if n not in out or out[n]['area'] < area:
                out[n] = {'plate':PLATES[n],'area':area,'dims':[int(c[3]),int(c[4])],'bpc':int(c[7]),'pdfimages_encoding':c[8]}
    assert set(out) == set(PLATES)
    return out


def connected(binary):
    """Fetch 8-connected regions by flood-fill for a separate count from scipy.ndimage.label."""
    nodes = {(int(a),int(b)) for a,b in np.argwhere(binary)}
    neighbor = [(i,j) for i in (-1,0,1) for j in (-1,0,1) if (i,j)!=(0,0)]
    out=[]
    while nodes:
        a=min(nodes); nodes.remove(a)
        todo=[a]; region=[a]
        while todo:
            y,x=todo.pop()
            for dy,dx in neighbor:
                b=(y+dy,x+dx)
                if b in nodes:
                    nodes.remove(b); todo.append(b); region.append(b)
        ys,xs=zip(*region)
        h,w=max(ys)-min(ys)+1,max(xs)-min(xs)+1
        if min(h,w)>=3 and max(h,w)>=4 and len(region)>=12:
            out.append([w,h,len(region)])
    return out


def detail(img, xyxy):
    a,b,c,d=xyxy; pad=20
    im=np.asarray(img.crop((a-pad,b-pad,c+pad,d+pad)),dtype=float)
    dark=[]
    for band in np.moveaxis(im,2,0):
        d0=gaussian_filter(band,4.0)-gaussian_filter(band,0.65)
        dark.append(d0[pad:pad+d-b,pad:pad+c-a] >= 10.0)
    return connected(np.logical_and.reduce(dark))


def recheck(paths):
    orig = paths.original
    assert digest(orig / 'SHA256SUMS') == MANIFEST
    locks={f:check(orig,f) for f in ['SHA256SUMS','PLAN-LOCK','ALIGNMENT-LOCK']}
    for kind, h in INPUT_SHA.items():
        assert digest(getattr(paths,kind)) == h, kind
    figs=plateinfo(paths.book)
    orig_layers, orig_count=(orig/'local_pixels.tsv').read_text().strip().split('\n\n',1)
    for line in orig_layers.splitlines()[1:]:
        n, bpc, dims, enc =line.split('\t'); i=figs[int(n)]
        assert int(bpc)==i['bpc'] and i['dims']==list(map(int,dims.split('x')))
        assert i['pdfimages_encoding']=={'JPXDecode':'jpx','CCITTFaxDecode':'ccitt'}[enc]
    sources={'1006196':Image.open(paths.a).convert('RGB'),'1006277':Image.open(paths.b).convert('RGB')}
    with Image.open(paths.v) as va:
        sz={'1006197':va.size, **{k:v.size for k,v in sources.items()}}
    assert sz=={'1006196':(7993,3828),'1006197':(8135,3843),'1006277':(2686,3697)}
    sites={r['site']:(r['file'],tuple(int(r[q]) for q in ('x0','y0','x1','y1'))) for r in tabulate(orig/'sites.tsv')}
    ann={r['site']:r['disposition'] for r in tabulate(orig/'observations.tsv')}
    a=[k for k in sites if re.fullmatch(r'A[1-6]',k)]
    b=[k for k in sites if re.fullmatch(r'B2-[1-6]',k)]
    assert len(a)==len(b)==6 and set(sites)==set(a+b+list(CONTROLS))
    assert all(ann[k]=='?' for k in a+b) and 'no glyph observations scored' in ann['B']
    limits={'A':(5320,1480,5560,1610),'B2':(605,345,890,430)}
    for k in a+b:
        _,(x,y,u,v) = sites[k]
        r=limits['A' if k.startswith('A') else 'B2']
        assert x>=r[0] and y>=r[1] and u<=r[2] and v<=r[3]
    dims={}
    for line in orig_count.splitlines()[1:]:
        k, n_px, count, total, d =line.split('\t'); im, (x,y,u,v) = sites[k]
        p = detail(sources[im],(x,y,u,v))
        assert (u-x)*(v-y)==int(n_px) and len(p)==int(count) and sum(r[-1] for r in p)==int(total)
        assert p==([] if d=='-' else [list(map(int,s.split(','))) for s in d.split(';')]),k
        dims[k]=p
    assert set(dims)==set(sites)
    assert [len(dims[k]) for k in PAPER]==[3,0]
    overlap={}
    for q,r in combinations(sites,2):
        p,(x,y,u,v)=sites[q]; pp,(xx,yy,uu,vv)=sites[r]
        a0 = min(u,uu)-max(x,xx); b0=min(v,vv)-max(y,yy)
        if p==pp and min(a0,b0)>0:
            overlap[f'{q}|{r}']=a0*b0
    return {'frozen_manifest':MANIFEST,'fixed_counts':locks,'raw_dimensions':sz,'main_pdf_layers':figs,
            'tested_unresolved_area_counts':[len(a),len(b)],'original_B_scored':0,
            'overlap_pixels_in_boxes_or_control':overlap,'region_shape_support_for_dark_threshold_only':dims}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('original','book','a','v','b'):
        p.add_argument(name, type=Path)
    print(json.dumps(recheck(p.parse_args()),sort_keys=True,indent=2,ensure_ascii=False))

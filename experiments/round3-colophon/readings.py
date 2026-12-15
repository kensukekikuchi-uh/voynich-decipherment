#!/usr/bin/env python3
"""Small corpus diagnostic controls for selected manuscript readings."""
import sys
sys.dont_write_bytecode=True
import rubrics as R
import re,json
PAGES={'f100r':1006248,'f115r':1006274,'f116r':1006276,'f116v':1006277}
CROPS={'f100r':[210,660,228,131],'f115r':[1425,346,310,92]}
def run():
    R.URLS={f'{n}.jpg':f'https://collections.library.yale.edu/iiif/2/{n}/full/full/0/default.jpg' for n in PAGES.values()}
    out=dict(images=R.provenance(),crops_xywh=CROPS)
    for f in R.TRANS:
        txt=(R.D/f).read_text(encoding='latin1').splitlines()
        v={}
        for k in ['f100r.6','f115r.3','f116r.50','f116v.1','f104r.26','f105v.38','f107v.10','f115r.34','f104r.4','f107r.17','f113r.44','f113v.35']:
            line=next((s for s in txt if s.startswith('<'+k+',')),None)
            if line is not None:
                v[k]=re.sub('<[^>]*>','',line).strip().split('.')[-2:]
            else:v[k]=None
        out[f]=v
    out['dimension']='unmodified Yale public color JPEG; x y from top-left, then width height; visual comparison only'
    return out
if __name__=='__main__':(R.H/'readings.json').write_text(json.dumps(run(),indent=2)+'\n')


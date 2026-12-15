"""Verify Yale-photo provenance and strip pixels, without running original rendering code or writing images."""
import argparse, hashlib, math, json
from pathlib import Path

import numpy as np
from PIL import Image
PHOTO='2bf46dbeaaaab4a97075f46f503582da0eef2b352eb92277d7a3b6db1a3a0b8c'
AUTHOR='cb70cb2ab7468b1c9ab1a81addefb88e28cc9d849ee7c2faacbedb86e25186c2'
BODY='3e98b272b276d220ac5a17ac9ee0f82346ac7dc8bda3233105f6b50b15eae981'

def hashof(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def run(picturedir, photo, author):
    assert hashof(photo)==PHOTO
    arr=np.asarray(Image.open(photo).convert('RGB'))
    assert arr.shape==(3769,3028,3)
    layout=json.loads((picturedir/'layout.json').read_text())
    panels=[np.asarray(Image.open(picturedir/('panel%d.png'%i)).convert('RGB')) for i in range(1,7)]
    assert all(p.shape==(1025,536,3) for p in panels)
    strips={}
    outside=0; mismatch=0; samples=0
    for s,k in enumerate(layout):
        angles=[math.radians(k['center']+(i-228)/24) for i in range(456)]
        rad=np.arange(k['radius']+85,k['radius']-86,-1,dtype=float)
        x=1741+np.outer(rad,[math.sin(a) for a in angles]);y=1443-np.outer(rad,[math.cos(a) for a in angles])
        # Python's native +float folding can differ by a few ulp from author's numpy order only at a literal half-pixel.
        x=np.rint(x).astype(int);y=np.rint(y).astype(int)
        valid=(x>=0)&(x<arr.shape[1])&(y>=0)&(y<arr.shape[0])
        outside+=int((~valid).sum())
        cut=panels[s//5][(s%5)*205:(s%5)*205+171,52:508,:]
        strips[s+1]=cut
        mismatch+=int((cut[valid]!=arr[y[valid],x[valid]]).any(axis=-1).sum())
        mismatch+=int((cut[~valid]!=[178,178,178]).any(axis=-1).sum())
        samples+=cut.shape[0]*cut.shape[1]
    print('Yale raw', PHOTO)
    print('All strips sampled RGB: %d px; out of scan box %d; mismatched %d'%(samples,outside,mismatch))
    assert outside==0 and mismatch==0
    for c1,c2,start,end,shift in [(3,13,0,96,360),(17,26,360,456,-360),
                                      (28,29,0,96,360),(6,18,360,456,-360)]:
        eq=np.all(strips[c1][:,start:end]==strips[c2][:,start+shift:end+shift],axis=-1)
        print('Overlapping strips %02d/%02d, x in [%d,%d) and [%d,%d): RGB agreement %d/%d'%(c1,c2,start,end,start+shift,end+shift,np.sum(eq),eq.size))
        assert eq.all()
    if author:
        from lxml import html
        assert hashof(author)==AUTHOR
        tree=html.fromstring(author.read_bytes())
        t=tree.xpath('(//div[contains(@class,"plain") and contains(@class,"notranslate")])[1]')[0].text_content()
        assert hashlib.sha256(t.encode()).hexdigest()==BODY
        pages=t.split('\f')
        assert len(pages)==13
        print('Author public HTML and extracted text SHA match')
        for n,p in enumerate(pages,1):
            flags=[k for k in ('Figure 1:', 'The Eight 45-Degree Markers', '10:30', 'lower-left quadrant', 'small rounded', 'slight scribal offset', 'dairol', 'OCTOESOIC') if k.lower() in ' '.join(p.lower().split())]
            if flags: print('HTML text page',n,', '.join(flags))
        assert not tree.xpath('//img[contains(@alt,"marker glyph")]')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('source_folder',type=Path)
    p.add_argument('yale_f57v',type=Path)
    p.add_argument('--public-html',type=Path)
    a=p.parse_args()
    run(a.source_folder,a.yale_f57v,a.public_html)

if __name__=='__main__': main()


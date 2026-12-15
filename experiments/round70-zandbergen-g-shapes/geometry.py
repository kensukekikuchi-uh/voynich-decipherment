#!/usr/bin/env python3
"""Read public SSR word boxes for localization; Yale scans are separate inputs."""
from hashlib import sha256
from pathlib import Path
import json,re,sys

sel=Path(sys.argv[1])
data=Path(sys.argv[2])
sources=[]
for r in json.loads(sel.read_text()):
    f=r['folio']; n=str(r['line'])
    src=(data/(f+'.json')).read_bytes()
    d=json.loads(src)
    assert d['release']=='1.3.1'
    ref=f+'.'+n
    li=next((i for i,L in enumerate(d['lines']) if L[0]==ref), None)
    assert li is not None, ref
    ws=[(i,a) for i,a in enumerate(d['words'])
         if a[1]==li and a[0]==ref+'.w'+str(r['n_word']) and a[2] is not None]
    assert len(ws)==1, (r,ws)
    i,a=ws[0]
    assert r['word'] in a[3:6], (r,a)
    glyphs=[g for g in d['glyphs'] if g[0]==i]
    # Use U1-to-basic-EVA calculation only to place cue above the parallel shape.
    u1=re.findall("(?:cth|ckh|cph|cfh|ch|sh|[a-z])",r['word'])
    pos=u1.index('g') if r['group']=='within-g' else len(u1)-1
    assert len(u1)==len(glyphs), (r,glyphs)
    g=glyphs[pos][2]
    assert g is not None
    x,y,X,Y=a[2]
    x0,y0,X0,Y0=max(0,x-27),max(0,y-24),min(d['width'],X+27),min(d['height'],Y+27)
    item={**r,"word_pos":a[0],"atlas_word_choices":a[3:6],
          "atlas_glyph":glyphs[pos][1],"atlas_glyph_tier":glyphs[pos][3],
          "glyph_box":g,"word_box":a[2],"source_file":d['service'],
          "source_geometry_sha256":sha256(src).hexdigest(),
          "raw_dims":[d['width'],d['height']],
          "rect_xyxy":[x0,y0,X0,Y0],"axis_note":None if not d['lines'][li][4] else d['lines'][li][4][11]}
    item['url']=f"{d['service']}/{x0},{y0},{X0-x0},{Y0-y0}/full/0/default.jpg"
    sources.append(item)
print(json.dumps(sources,sort_keys=True,indent=2))

#!/usr/bin/env python3
"""Deterministically compose the 16 anonymous word crops; source images not redistributed."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json
from PIL import Image,ImageDraw

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--geometry",type=Path,default=Path('geometry.json'))
p.add_argument("--regions",type=Path,default=Path('photo'))
p.add_argument("--fallback",type=Path)
p.add_argument("--replay-map",type=Path)
p.add_argument("--out",type=Path,default=Path('.'))
a=p.parse_args()

def digest(buf):
    return sha256(buf).hexdigest()

def caption(c,s,x,y):
    g=ImageDraw.Draw(c)
    g.text((x,y),s,fill=(20,24,83))

maps=json.loads(a.fallback.read_text()) if a.fallback else {}
replay=json.loads(a.replay_map.read_text()) if a.replay_map else None
rmap={} if replay is None else replay['panels']
mark={}
geometry=json.loads(a.geometry.read_text())
canvas=[Image.new('RGB',(1016,712),'white') for _ in range(2)]
for i,r in enumerate(geometry):
    L=r['label']
    p0=a.regions/(L+'.jpg')
    x0,y0,x1,y1=r['rect_xyxy']
    coords=(x0,y0,x1,y1)
    fixed_p = rmap.get(L,{}).get('fetch_mode') if replay else None
    page_index,i0=divmod(i,8)
    px=i0%2*508
    py=i0//2*178
    pic = canvas[page_index]
    draw=ImageDraw.Draw(pic)
    caption(pic,L,px+8,py+14)
    note=None
    if p0.is_file() and fixed_p not in ('master fallback','missing'):
        source=p0.read_bytes()
        im=Image.open(BytesIO(source)).convert('RGB')
        assert im.size==(x1-x0,y1-y0), (L,im.size,coords)
        method='IIIF region'
        src_hash=digest(source)
    elif (r['folio'] in maps and maps[r['folio']] and fixed_p!='missing'):
        p,exp=maps[r['folio']][0]
        source=Path(p).read_bytes()
        src_hash=digest(source)
        assert src_hash==exp
        im=Image.open(BytesIO(source)).convert('RGB')
        assert list(im.size)==r['raw_dims']
        im=im.crop(coords)
        method='master fallback'
    else:
        im=None
        method='missing'
        src_hash=None
    mark[L]={'fetch_mode':method,'source_hash':src_hash,
             'master_url':r['source_file']+'/full/full/0/default.jpg' if method=='master fallback' else None}
    if im is not None:
        g=r['glyph_box']
        size=im.size
        im.thumbnail((448,136),Image.Resampling.LANCZOS)
        if im.width<300 and im.height<110:
            u=min(448/im.width,122/im.height)
            im=im.resize((round(im.width*u),round(im.height*u)),Image.Resampling.LANCZOS)
        w,h=im.size
        x=px+(508-w)//2
        y=py+28
        bit=int(round(((g[0]+g[2])*0.5-x0)/size[0]*w))
        pic.paste(im,(x,y))
        draw.line((x+bit,py+11,x+bit,py+23),fill='#2659a5',width=2)
        draw.line((x+bit-4,py+18,x+bit,py+24,x+bit+4,py+18),fill='#2659a5',width=2)
        mark[L].update(location=[page_index,x,y,w,h],cue_x=x+bit)
    else:
        draw.text((px+85,py+50),"No verified crop",fill=(80,80,80))
    if replay:
        assert mark[L]==rmap[L], (L,mark[L],rmap[L])
hashes={}
for i,pic in enumerate(canvas,1):
    fout=a.out/f'anon-{i}.png'
    pic.save(fout,optimize=True)
    hashes[fout.name]=digest(fout.read_bytes())
if replay:
    assert hashes==replay['anonymous_sha256']
print(json.dumps({'panels':mark,'anonymous_sha256':hashes},sort_keys=True,indent=2))

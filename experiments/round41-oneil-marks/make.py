"""Blind, shuffled strip extraction. Coordinates in native Yale 1006187."""
from pathlib import Path
from hashlib import sha256
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import math, os,random,json
P=Path(__file__).resolve().parent
R=Path(os.environ.get('VM_ROOT',P.parent))
def digest(p):return sha256(p.read_bytes()).hexdigest()
def polar(x,y):
    return math.degrees(math.atan2(x-1741,1443-y))%360
def inner(a):
    # Training and held-out coordinate table from an earlier unrelated study
    return polar(650+(960+0.984*810*math.sin(math.radians(a)))*2100/1850,
                 165+(1132-810*math.cos(math.radians(a)))*2100/1850)
def questions():
    for fname,h in [('training.json','3687e1351b8b74f5ff8fdf15d03dcdf04c68ca24f9c7f1ff046f1ebb87a1b3ea'),
                    ('held-centers.json','c4fe08e579eefd020bc7480de4c84b08e2b4352734205bced766cbf118194de3')]:
        path=R/'round3-repeat-transfer'/fname
        if path.exists():assert digest(path)==h
    q=[dict(kind='outer',center=(15*i+8.443)%360,radius=1120) for i in range(24)]
    for a,delta in zip([-52.0,47.8,136.9,221.2],[3.1,-5.5,0.9,-2.3]):
        q.append(dict(kind='positive',center=(inner(a)+delta)%360,radius=920,anchor=inner(a),x=228-24*delta))
    for a in (-42.2,146.7):
        q.append(dict(kind='distractor',center=inner(a),radius=920))
    random.Random(574108).shuffle(q)
    return q
def extract(im,q):
    # 456 samples left-inclusive. Distinct unwrapped sampling bands
    # seek to minimize resampling artifacts. Out of page: neutral gray.
    u=np.deg2rad(q['center']+(np.arange(456)-228)/24)[None,:]
    r=(q['radius']+85-np.arange(171))[:,None]
    x=np.rint(1741+r*np.sin(u)).astype(int)
    y=np.rint(1443-r*np.cos(u)).astype(int)
    valid=(x>=0)&(y>=0)&(x<im.shape[1])&(y<im.shape[0])
    p=np.full((171,456,3),178,dtype=np.uint8)
    p[valid]=im[y[valid],x[valid]]
    return Image.fromarray(p)
def make():
    src=Path(os.environ.get('F57_IMAGE','/tmp/vm-units/sign/f57v.jpg'))
    assert digest(src)=='2bf46dbeaaaab4a97075f46f503582da0eef2b352eb92277d7a3b6db1a3a0b8c'
    im=np.asarray(Image.open(src).convert('RGB'))
    assert im.shape==(3769,3028,3)
    font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    large=ImageFont.truetype(font,20); small=ImageFont.truetype(font,12)
    q=questions()
    for j in range(6):
        plate=Image.new('RGB',(536,5*205),'white'); d=ImageDraw.Draw(plate)
        for i in range(5):
            u=5*j+i;top=205*i
            strip=extract(im,q[u])
            plate.paste(strip,(52,top))
            d.text((4,top+74),f'{u+1:02d}',font=large,fill='#174198')
            for t in range(0,457,12):
                x=52+t
                d.line((x,top+171,x,top+(179 if t%48==0 else 175)),fill='#214474',width=1)
                if t%48==0:d.text((x,top+180),str(t),font=small,fill='#254b81',anchor='mt')
        name=P/('panel%d.png'%(j+1));plate.save(name)
        print(name.name,digest(name))
    (P/'layout.json').write_text(json.dumps(q,indent=2)+'\n')
if __name__=='__main__':make()

"""Approximate cap geometry from fixed Yale image. Does not classify glyphs."""
import argparse,hashlib,json,math
from collections import Counter
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import binary_opening,label,map_coordinates

D=Path(__file__).resolve().parent
EXPECTED_RAW='709419c3c6861c216b1746261884e08a38f1b5a2b052ad129e78cdd73697b5e9'
EXPECTED_GEO='8c87206b331c5f419a0e27c8e078c0e2abe1b77a071f8eba8b430657f1cf0cb4'
EXPECTED_PLATE='9200104553e745fb3ffb069a03ec27ee0d2e53b90e154bb6b27fb3216212c264'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def extract(raw,geo):
    assert sha(raw)==EXPECTED_RAW and sha(geo)==EXPECTED_GEO
    base=json.loads(geo.read_text())
    cx,cy=base['center_approx']
    orig=Image.open(raw).convert('RGB')
    im=np.asarray(orig.crop((1045,900,2755,2505))).astype('int16')
    r,g,b=np.moveaxis(im,-1,0)
    y,x=np.indices(im.shape[:2])
    rad=np.hypot(x+1045-cx,y+900-cy)
    def masks(a,c):
        f=binary_opening((g-r>a)&(g-b>c)&(g<140)&(rad>365)&(rad<615),
                         structure=np.ones((3,3)))
        labs,_=label(f,np.ones((3,3)))
        comp=[]
        for j,total in list(enumerate(np.bincount(labs.ravel())))[1:]:
            if total<=350: continue
            yy,xx=np.where(labs==j)
            yj=float(yy.mean()+900)
            xj=float(xx.mean()+1045)
            theta=math.degrees(math.atan2(yj-cy,xj-cx))
            comp.append((theta,math.hypot(yj-cy,xj-cx),int(total),xj,yj))
        return sorted(comp)
    control=dict()
    readings={}
    for a,c in ((0,8),(4,12),(7,13),(10,15)):
        readings[a,c]=masks(a,c)
        control[f'{a}/{c}']=len(readings[a,c])
    caps=readings[4,12]
    assert len(caps)==len(readings[7,13])==28
    orig_angles=[r['view_axis_degrees'] for r in base['rows']]
    def angle_delta(x,y):
        return abs((x-y+180)%360-180)
    matches=[int(np.argmin([angle_delta(ang,b[0]) for b in caps])) for ang in orig_angles]
    assert matches==list(range(28))
    shift=max(angle_delta(ang,caps[i][0]) for i,ang in enumerate(orig_angles))
    assert shift<6
    rad_seq=sorted(v[1] for v in caps)
    left,right=max(zip(rad_seq,rad_seq[1:]),key=lambda t:t[1]-t[0])
    split=(left+right)/2
    targeted={v['n'] for v in json.loads((D/'CROP-KEY.json').read_text())['slots']}
    out=[]
    pix=np.asarray(orig.crop((0,0,3250,3100)))
    for i,(theta,r,p,x,y) in enumerate(caps,4):
        row=dict(n=i, xy=[round(x,1),round(y,1)], clockwise_degrees=round(theta,2), outward_radius_px=round(r,1),
                 threshold_component_pixels=p,band='short-cap-radius' if r<split else 'long-cap-radius')
        if i in targeted:
            ang=np.radians(theta)
            rs=np.arange(r-102,r-69,1)[None,:]
            vs=np.arange(-8,9,1)[:,None]
            u=cx+rs*np.cos(ang)+vs*np.sin(ang)
            v=cy+rs*np.sin(ang)-vs*np.cos(ang)
            rr=np.stack([map_coordinates(pix[...,j],[v,u],order=1) for j in range(3)],axis=-1)
            row['local_body_median_RGB']=np.median(rr.reshape(-1,3),axis=0).astype(int).tolist()
        out.append(row)
    return dict(cap_order=out, center_from_R5=[cx,cy], spacing_match_to_R5_max_degrees=round(shift,2),
                radius_band_boundary_px=round(split,2), radius_band_counts=dict(Counter(a['band'] for a in out)),
                alternate_component_threshold_counts=control)
def plate(raw,out):
    fixed=json.loads((D/'CROP-KEY.json').read_text())
    pix=np.asarray(Image.open(raw).crop((0,0,3250,3100)).convert('RGB'))
    cx,cy=fixed['center_xy']
    cells=[]
    for row in fixed['slots']:
        a=np.radians(row['angle_deg'])
        rs=np.arange(825,361,-1,dtype=float)[None,:]
        vs=np.arange(-63,64,dtype=float)[:,None]
        u=cx+rs*np.cos(a)+vs*np.sin(a)
        v=cy+rs*np.sin(a)-vs*np.cos(a)
        cell=np.stack([map_coordinates(pix[...,j],[v,u],order=1) for j in range(3)],axis=-1)
        cells.append(Image.fromarray(cell).convert('RGB'))
    w,h=cells[0].size
    dx,dy=w+49,h+18
    sheet=Image.new('RGB',(dx*3,dy*3),'#f9fafb')
    ink=ImageDraw.Draw(sheet)
    for i,im in enumerate(cells):
        row,col=divmod(i,3)
        sheet.paste(im,(col*dx+38,row*dy+8))
        ink.text((col*dx+8,row*dy+59),f'{i+1:02}',fill='#252b3c')
    with out.open('xb') as f:
        sheet.save(f,format='PNG')
    assert sha(out)==EXPECTED_PLATE, 'same-dependency PNG byte hash differs; compare source and actual pixel data separately'
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--raw',required=True,type=Path)
    p.add_argument('--geo',required=True,type=Path)
    p.add_argument('--plate',type=Path)
    a=p.parse_args()
    result=extract(a.raw,a.geo)
    if a.plate:
        plate(a.raw,a.plate)
    print(json.dumps(result,sort_keys=True,indent=2))

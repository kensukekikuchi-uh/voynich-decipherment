"""A small reproducible JPEG-column sanity check, not handwriting classification."""
import argparse,hashlib,json,pathlib
from PIL import Image
pa=argparse.ArgumentParser(description=__doc__)
pa.add_argument('f80',type=pathlib.Path)
pa.add_argument('f81',type=pathlib.Path)
o=pa.parse_args()
specs=[
('f80v.22',o.f80,'29c94fba8ec872eb71faab93fc4a02e09cd4ef31d1b9001bd44f011d141cfb0b',
 (1015,1728,1340,1760),(1050,1085,1110),(1188,1201,1215),(1250,1280,1310)),
('f81r.21',o.f81,'e5e83f606eb9c3089051035f53ea694bcb1dadb5a93ee0064019c903ec6802fe',
 (602,1990,899,2026),(617,647,677),(754,768,787),(821,846,875)),
]
outs={}
for name,p,h,box,l,c,r in specs:
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    im=Image.open(p).convert('L')
    tx,ty,rx,ry=box
    q={}
    for T in (100,105,110,120,130):
        ink=[x for x in range(tx,rx) if sum(im.getpixel((x,y))<T for y in range(ty,ry))>=2]
        gaps={}
        for called,(a,mid,b) in zip(('left_adjacent','inside','right_adjacent'),(l,c,r)):
            left=max(x for x in ink if a<=x<mid)+1
            right=min(x for x in ink if mid<=x<b)
            gaps[called]=[left,right,right-left]
        assert gaps['inside'][-1]<min(gaps['left_adjacent'][-1],gaps['right_adjacent'][-1])
        q[T]=gaps
    outs[name]={'xyxy':box,'thresholds':q}
print(json.dumps(outs,indent=2,sort_keys=True))

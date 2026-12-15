"""Retrospective, deterministic texture/geometry check on seven selected Fuchs plates.
No species classification. Original plates go in CACHE1.
Analyze rectangular image bounds, not type as evidence of a copied woodblock.
"""
import csv,sys,hashlib
from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
import json
R={
'p689-1542':('basel-544398.jpg',(32,90,737,1135)),
'plate395-1543':('basel-530094.jpg',(171,143,990,1395)),
'p398-1545':('basel-113515.jpg',(260,163,996,1465)),
'p398-1549-thumbnail':('bhl-8103997.jpg',(18,70,139,250)),
'p398-1542-hazel':('basel-544107.jpg',(300,80,971,1139)),
'p686-1542':('basel-544395.jpg',(276,139,980,1095)),
'p395-1545':('basel-113512.jpg',(15,191,739,1466)),
}
B=Path(sys.argv[1]); man=Path(sys.argv[2])
refs={r['cache_filename']:r['sha256'] for r in csv.DictReader(man.read_text().splitlines(),delimiter='\t')}
A={}
for key,(f,box) in R.items():
 p=B/f
 assert hashlib.sha256(p.read_bytes()).hexdigest()==refs[f],f
 with Image.open(p) as im:
  a=np.asarray(im.convert('L').crop(box).resize((256,256),Image.Resampling.BILINEAR),dtype=float)
 # Use only y=16% to 72%; include root area only in separate direct visual log.
 # This avoids most headings and root caption marks and cannot claim root geometry.
 a=(gaussian_filter(a,12)-a).clip(0,96)
 A[key]=a
pairs=[
('p689-1542','plate395-1543','expected linked design, known same handedness'),
('p689-1542','p398-1545','expected linked design, known opposite handedness'),
('p689-1542','p398-1549-thumbnail','expected linked design, check handedness'),
('p689-1542','p398-1542-hazel','same printed p398 of different edition is distractor'),
('p689-1542','p395-1545','nearby different Solanum picture as distractor'),
('p686-1542','p395-1545','comparison pair of neighbouring design, known linked other plate'),
('p398-1545','p398-1549-thumbnail','compare same pagination pocket editions'),
]
result=[]
for p,q,role in pairs:
 for smooth in (1.7,3.5):
  a=gaussian_filter(A[p],smooth)[42:184,30:226].ravel()
  ac=a-a.mean();an=np.linalg.norm(ac)
  scores={}
  for mirror in (False,True):
   v=gaussian_filter(A[q][:,::-1] if mirror else A[q],smooth)
   def calc(dy,dx):
    b=v[42+dy:184+dy,30+dx:226+dx].ravel()
    b=b-b.mean()
    return float(np.sum(ac*b)/(an*np.linalg.norm(b)))
   score,dy,dx=max((calc(dy,dx),dy,dx) for dy in range(-12,13,2) for dx in range(-12,13,2))
   scores['mirrored' if mirror else 'same']=[round(score,6),dy,dx]
  result.append(dict(a=p,b=q,role=role,smoothing=smooth,correlation_y_x=scores))
print(json.dumps({'crops_pil_xyxy':R,'comparison_y_range':[42,184],'comparison_x_range':[30,226],'shift_ranges_max_px':12,'fixed_step':2,'pair_results':result},ensure_ascii=False,indent=2,sort_keys=True))

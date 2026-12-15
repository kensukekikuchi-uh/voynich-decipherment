"""Offline numerical and integrity tests. Does not require images, manuscript transcription or network."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import json
H=Path(__file__).resolve().parent
def load(x):return json.loads((H/x).read_bytes())
for f in ['PLAN.sha256','LOCK','LOCK-RECTO','SHA256SUMS']:
 for line in (H/f).read_text().splitlines():
  h,x=line.split(maxsplit=1)
  assert sha256((H/x).read_bytes()).hexdigest()==h,x
d=load('key.json');b=load('boxes.json');a=load('color.json');src=load('sources.json')
assert len(b)==29 and len(d)==32
assert len(src)==24 and len(load('durham-details.json'))==12
counts={}
for k,row in a['samples'].items():
 key=d[k];r=b[key['line']-1];x,y,w,h=key['roi'];u,v=src[key['folio']+'.jpg']['size']
 assert 0<x<x+w<u and 0<y<y+h<v and [x+w//2,y+h//2,w,h]==r[2:6]
 assert key['name']==r[0] and key['folio']==r[1]
 counts.setdefault(row['category'],Counter())[row['reading']]+=1
assert counts==a['totals']
assert counts['COL']=={'あり':6,'不確実':5,'認めず':4} and counts['native']['あり']==3 and counts['decoy']['あり']==0
tx=load('text.json');assert tx['ZL']['controls']==tx['RF']['controls']
assert all(tx[a]['controls']=={} for a in ('IT','VT','GC'))
for k in ('ZL','IT','VT','RF'):
 for seq,loc in tx[k]['relaxed'].items():
  assert len(loc)==int(k in ('ZL','RF'))
r=load('registration.json')
for k,n in zip(['red','green','blue','wrongOrientation'],[9,4,2,0]):
 s=r[k];l=s['detailsLocal'];assert s['local']==len(l)==26
 assert n==s['localOK']==sum(a[5]>=.15 for a in l)
 assert s['gate']==(k in ('red','green'))
 if k!='wrongOrientation':
  v=s['crossing']['strip']['25'];assert v['N']==999 and v['qLow']==v['nLow']/999
assert r['red']['crossing']['strip']['25']['nLow']==536
assert [row['area20'] for row in load('distances.json')['red']]==[1.8,25.1,34.2]
print('PASS: 29 anonymous crops; all 13 source rows in 15 crops plus 1 LET, 10 decoys and 3 native controls; 5 transcript records; 4 registrations; 999 shifts.')

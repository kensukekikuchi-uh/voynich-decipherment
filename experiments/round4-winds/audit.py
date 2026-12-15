from pathlib import Path
from hashlib import sha256
import json,sys,re
B=Path(__file__).resolve().parent
def dig(p):return sha256(p.read_bytes()).hexdigest()
for n,h in [('before','9ed89db5b1ecbead0c949a1647b780c0e699f80c55ddab24ac304c51c6394c35'),('first','2cd4537d1e1211e7bd0982e0971d49cc13634383db1e343e3beed04c5f046484')]:
 assert dig(B/(n+'.md'))==h,(n,dig(B/(n+'.md')))
r=json.loads((B/'observations.json').read_text());keys=['NW','NE','SE','SW']
m=[len(r[k]['heads']) for k in keys]
l=[len(r[k]['heads'])-len(r[k]['faint'])for k in keys]
for k in keys:
 q=r[k];x0,y0,x1,y1=q['box']
 assert all(0<x<x1-x0 and 0<y<y1-y0 for x,y in q['heads'])
 assert not q['body']
 assert all(i<len(q['heads'])for i in q['faint'])
print('M:',m,'strict sensitivity',l,'total',sum(l),sum(m),'NW->correct',sum(z==m[0] for z in m[1:]),'/3')
assert sum(l)>12
a=r['w4'];b=r['w5'];c=r['w6'];assert a['titles']==b['titles']==c['titles']==12
assert a['spokes']==b['spokes']==12 and c['spokes']==0
print('W: cardinal positions',[b['catalogue_slots'][i]for i in a['cardinal_slots']])
assert not set(b['catalogue_slots']).intersection(c['normalized_zodiac'])
for w in ['ZL','IT']:
 print(w,'corner titles (loci), not per-face labels:',[len(r[k]['titles'][w])for k in keys])
if '--raw' in sys.argv or '--fetch' in sys.argv:
 from fetch import C,get
 s=json.loads((B/'sources.json').read_text())
 for z in s:
  if '--fetch' in sys.argv:get((z['name'],z['url']))
  assert dig(C/z['name'])==z['sha256'],z['name']
 for n in ['ZL3b-n.txt','IT2a-n.txt']:
  x=(C/n).read_bytes().decode('latin1')
  ids=[int(z)for z in re.findall(r'^<f67v2\.(\d+),[+@&]La>',x,re.M)]
  assert sorted(ids)==sorted([19,20]+sum([r[k]['titles'][n[:2]]for k in keys],[])),(n,ids)
 print('All image, catalogue and transcription hashes verified, including f67v2 La loci.')

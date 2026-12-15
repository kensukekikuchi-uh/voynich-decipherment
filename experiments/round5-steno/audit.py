"""Independent reproducibility certificate, without republishing the Senate or archival scans."""
from pathlib import Path
import hashlib,random,re,json,os,gzip
from statistics import median
import decode as d
D=Path(__file__).resolve().parent
target=json.loads((D/'verification.json').read_text())
def shuffles():
 r=random.Random(14110628)
 for flag in ('all_key','fixed_nulls'):
  ix=[n for n,k in sorted(d.KEY.items()) if flag=='all_key' or k]
  for i in range(4095):
   seq=ix[:];r.shuffle(seq)
   x=d.KEY|dict(zip(ix,(d.KEY[k]for k in seq)))
   yield flag,i,x
def calls(k):
 return [''.join(k.get(n,'?')for n in sum(a,[]))for a in d.ro()]
def review():
 refs=d.plain()
 src=(d.REF/'IT.html').read_bytes()
 assert d.hc(src)=='acbdf606ec93b4f20f8f56cad2eabf3c458ee6113cc4fe859f7082d452591679'
 short=next(s for s in src.decode().splitlines()if s.startswith('Similiter '))
 pub=d.latin(short)
 base=calls(d.KEY)
 out={'source_example':{'length':len(short),'normalized_sha':d.hc(pub.encode()),'common_exact':[d.match(q,pub)['length']for q in base],'distance':[d.semi(q,pub)[0]for q in base]}}
 for mode,lines in refs.items():
  s=''.join(lines)
  assert d.hc(s.encode())==target['arms'][mode]['sha']
  out[mode]={key:[[],[]]for key in ('all_key','fixed_nulls')}
  rr=[sum(a,[])for a in d.ro()]
  for flag,i,k in shuffles():
   for j,l in enumerate(rr):
    q=''.join(k.get(n,'?')for n in l)
    score=d.semi(q,s)[0] if q else 1
    out[mode][flag][j].append([score,max(len(q),1)])
 raw=json.dumps(out,sort_keys=True,separators=(',',':')).encode()
 (D/'nulls.json.gz').write_bytes(gzip.compress(raw,mtime=0))
def audit():
 assert d.tests()==target['independent_checks']
 assert json.loads(json.dumps(d.signs()))==target['signature']
 for line in (D/'LOCKED.sha256').read_text().splitlines():
  ck,src=line.split()
  p=D/src
  if src=='independent.txt':
   if (d.REF/src).exists():assert d.hc((d.REF/src).read_bytes())==ck
   continue
  assert d.hc(p.read_bytes())==ck
 values=json.loads(gzip.decompress((D/'nulls.json.gz').read_bytes()))
 readings=[sum(a,[])for a in d.ro()]
 primary=calls(d.KEY)
 for flag,i,k in shuffles():
  for r,raw in enumerate(readings):
   den=max(1,sum(len(k.get(n,'?'))for n in raw))
   for mode in ('visible','expanded'):
    assert den==values[mode][flag][r][i][1]
 for mode in ('visible','expanded'):
  for r,obs in enumerate(target['arms'][mode]['readers']):
   assert d.hc(primary[r].encode())==obs['decodeSHA']
   for flag,expected in obs['p'].items():
    pairs=values[mode][flag][r]
    assert len(pairs)==4095
    v=[x/y for x,y in pairs]
    hits=sum(x*obs['lenRead']<=y*obs['edits']for x,y in pairs)
    assert expected=={'ties_or_better':hits,'p':(hits+1)/4096,'median':median(v),'min':min(v),'distances_sha':d.hc(json.dumps(v).encode())}
 print('Checked 8 x 4095 score/denominator series, 2 reader outputs, 2 mask sizes, original K and independent small edit tests. No Senate transcription needed for this audit; scores assumed, not independently measured.')
if __name__=='__main__':
 import sys
 if '--recreate'in sys.argv:review()
 audit()


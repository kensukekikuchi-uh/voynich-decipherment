"""Lightweight inspection of stored measurements using Python only. This is not a reread of the comparators."""
from pathlib import Path
import json,gzip,sys,collections,hashlib
D=Path(__file__).resolve().parent
def read(s):return json.loads((D/(s+'.json')).read_text())
def main():
 sources=read('sources');checks=read('checks');data=read('intervals')['data']
 proofs=json.loads(gzip.decompress((D/'factors.gz').read_bytes()))
 counts=collections.Counter();records={};relaxed={}
 for key,s in sorted(sources.items()):
  if not key.endswith(':full'):continue
  records[key]={'M':s['N'],'uncertain':s['U'],'floor':(s['N']*9+9)//10,'limits':{}}
  for tag,t in sorted(proofs.items()):
   n=checks['controls'][tag]['N'];q=t[key];primary=data[tag][key]
   floor=q['floor'];mx=q['maxBoth'];status=q['status']
   assert mx==primary['maxBoth']and floor==records[key]['floor']
   if n<floor:assert status=='short'
   elif mx<floor:assert status=='LZ'
   else:
    g=q['whole']['bound']
    if g<floor:assert status=='freq-whole'
    else:
     assert status=='freq-cover'and max(r['bound']for r in q['covers'])==q['maxCover']<floor
   counts[status]+=1
   records[key]['limits'][tag]=dict(status=status,LZ=mx,targetChars=n,frequency=q.get('maxCover',q.get('whole',{}).get('bound')))
  relaxed[key]={}
  for p in ('75','80','90','100','120'):
   eligible=[tag for tag in proofs if p in data[tag][key]['floor']]
   passed=[tag for tag in eligible if data[tag][key]['floor'][p]['longEnough']]
   relaxed[key][p]={'eligible':len(eligible),'notExcludedByLZAlone':sorted(passed)}
 assert counts==read('proof-audit')['cases']
 print(dict(counts));print('known vs shuffled:',read('proof-audit')['controls'])
 print('ZL M:T raw:')
 for tag in sorted(proofs):
  print(tag,[records['ZL:'+k+':raw:full']['limits'][tag] for k in ('M','T')])
 b=(json.dumps(dict(summary=counts,primary=records,LZonly=relaxed),indent=1,sort_keys=True)+'\n').encode()
 if '--check' in sys.argv:assert b==(D/'summary.json').read_bytes()
 else:(D/'summary.json').write_bytes(b)
 print('summary.json',hashlib.sha256(b).hexdigest())
if __name__=='__main__':main()

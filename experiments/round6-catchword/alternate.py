"""Complementary check only, not the registered P0 count. No speculative glyph completion."""
import json,re,sys
from pathlib import Path
from collections import defaultdict
end=[32,40,48,56]
pg={f'f{v}v' for v in end}|{f'f{v+1}r' for v in end}
def read(split):
 by=defaultdict(list)
 for raw in Path(sys.argv[1]).read_text(encoding='latin1').splitlines():
  z=re.match(r'^<(f\d+[rv])\.(\d+),([^>]+)>\s*(.+)',raw)
  if not z or z[1] not in pg or z[3][1:] not in ('P0','Pc','Pr'):continue
  s=re.sub('<[^>]*>','',z[4].replace('<->','.'))
  s=s.replace('{','').replace('}','').replace("'",'').replace(',','.' if split else '')
  by[z[1]] += [w for w in s.split('.') if w]
 return by
def ex(s):
 assert '@' not in s and '?' not in s
 z=re.search(r'\[([^:\]]+):([^\]]+)\]',s)
 if not z:
  assert re.fullmatch('[a-z]+',s)
  return {s}
 return set.union(*(ex(s[:z.start()]+v+s[z.end():]) for v in z.groups()))
r=[]
for split in (True,False):
 b=read(split)
 for n in end:
  a=b['f'+str(n)+'v'][-5:]
  v=b['f'+str(n+1)+'r'][0]
  q=[k for k in range(1,6) if ex(v).intersection(ex(a[-k]))]
  r.append(dict(weak_comma_split=split,from_verso=n,last5_including_nonP0=a,to_recto=n+1,first=v,possible_length_after_first_signword=q))
print(json.dumps(r,indent=2))


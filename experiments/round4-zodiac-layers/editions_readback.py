from pathlib import Path
import json,re
from sources import data

wanted={
 'f70v2.33':None,
 'f70v1.16':'oteoeey',
 'f71r.18':'okeeody',
 'f71v.18':None,
 'f72r1.18':None,
}
result={}
for name in ['ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt']:
 d={}
 for line in data(name).decode('latin-1').splitlines():
  m=re.match(r'^<([^,]+),.(..)>\s*(.*)$',line)
  if m is None or m[1] not in wanted:continue
  prose=re.sub(r'<[^>]*>','',m[3].replace('<->','.'))
  words=re.split('[.,]',prose)
  if wanted[m[1]]:assert wanted[m[1]] in words,(name,m[1])
  # Do not copy entire edition rows; record target assertion and ambiguous central star spelling.
  d[m[1]]={'kind':m[2],'length':len(words),'central_star_word':words[0] if m[1]=='f70v2.33' else None,
          'verified_token':wanted[m[1]]}
 assert d.keys()==wanted.keys(), (name,d)
 result[name]=d
print(json.dumps(result,sort_keys=True,indent=2))

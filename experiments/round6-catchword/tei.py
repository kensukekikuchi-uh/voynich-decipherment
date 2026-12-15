"""Separate scope of Cambridge TEI catchword notices, not presence reconstructed from them."""
from xml.etree import ElementTree as ET
from pathlib import Path
import re,json,sys
folder=Path(sys.argv[1])
ms=[('add','MS-ADD-09308.xml')]+[(x,'cw-'+x+'.xml') for x in ['pet','nh','trin','kk']]
def flat(n):return ' '.join(''.join(n.itertext()).split())
out={}
for code,file in ms:
 x=ET.parse(folder/file);parent={b:a for a in x.iter() for b in a}
 out[code]=[]
 for a in x.findall('.//{*}catchwords'):
  up=a
  while not up.tag.endswith(('msPart','msDesc')):up=parent[up]
  label=flat(up.find('{*}msIdentifier'))
  out[code].append(dict(ancestor=up.tag.split('}')[-1],scope=label,negative='no ' in flat(a).lower(),notice_length=len(flat(a))))
 if code=='add':
  assert [m['negative'] for m in out[code]]==[True,False]
  parts=x.findall('.//{*}msPart')
  assert len(parts)==2
  assert '1-80' in flat(parts[1].find('.//{*}collation'))
  ab={}
  for p in x.findall('.//{*}pb'):
   tags=list(parent[p]);i=tags.index(p)+1
   if i<len(tags) and tags[i].tag.endswith('}ab'):ab[p.get('n')]=flat(tags[i])
  part={k:v for k,v in ab.items() if re.fullmatch(r'\d+[rv]',k) and v and 1<=int(k[:-1])<=90}
  word='fenel'
  out['add_lookup']={'paired_first_and_last':{k:[part[k].split()[0],part[k].split()[-1]] for k in ('8v','9r','16v','17r')},
     'n_nonempty_numeric_1_90_pb_followed_by_ab':len(part),
     'target':word,'started_by_target':[k for k,v in part.items() if v.split()[0].lower()==word],
     'n_target_occurrences':sum(len(re.findall(r'\b'+word+r'\b',v.lower())) for v in part.values())}
print(json.dumps(out,indent=2,ensure_ascii=False))

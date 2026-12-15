"""BLB Karlsruhe K 2790, f.160v. Distinct dated process witness."""
import json
from pathlib import Path
from acquire import D,fetch
ms='https://digital.blb-karlsruhe.de/i3f/v20/5956460/manifest'
data={}
p,data['manifest']=fetch(('kh.json',ms))
cs=json.loads(p.read_bytes())['sequences'][0]['canvases']
(c,)=[c for c in cs if c['label']=='160v']
service=c['images'][0]['resource']['service']['@id']
assert service=='https://digital.blb-karlsruhe.de/i3f/v20/5967548'
p,data['original']=fetch(('kh160v.jpg',service+'/full/full/0/default.jpg'))
s=json.dumps(data,indent=1)+'\n'
f=Path('karlsruhe.json')
if f.exists():assert f.read_text()==s
else:f.write_text(s)
print(data['original'])

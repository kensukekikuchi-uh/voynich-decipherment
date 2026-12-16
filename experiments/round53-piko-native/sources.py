"""Collect the public material metadata without copying the source texts."""
from pathlib import Path
import os,json
def load(p):return json.loads(Path(p).read_text())
d={k:v for k,v in load(Path(os.environ['VM_ROOT'])/'round52-piko'/'SOURCES.json').items()if k!='Y:f56v.jpg'and k not in ('C:52piko19.htm','C:52piko22.htm')}
d.update({'C:'+v['filename']:v for v in load('calendar.json')['edition'].values()})
w=load('full.json')['osmhb']
d['W:'+w['archive']]={k:w[k] for k in ('sha256','url','books')}
s=json.dumps(d,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
target=Path('SOURCES.json')
if target.exists():assert target.read_text()==s
else:target.write_text(s)

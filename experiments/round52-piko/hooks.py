"""Initialize input metadata when reproducing without a sibling R12 report. No downloading."""
from common import *
from external import books
p=R/'round12-hannig-terms'/'historic.json';data=json.loads(Path('SOURCES.json').read_text())
seed={b:data['M:'+('hsearch5.json'if b=='Exodus'else 'han-'+b+'.json')]for b in books}
if not p.exists():
 p.parent.mkdir(exist_ok=True,parents=True)
 with p.open('x')as f:f.write(dump({'anchors':seed}))
else:assert json.loads(p.read_text())['anchors']==seed

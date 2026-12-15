"""Check two Q20 spots that generated a candidate, not a gloss."""
import os,re,zipfile,json
from pathlib import Path
from key import key
src=Path(os.environ['VOY_MARG_DATA'])
with zipfile.ZipFile(src/'m30kb2.zip') as arch:
 f=key(arch)
 ev=arch.read('data/voynich_eva_transcription.txt').decode('latin1')
panel={}
for n,par,j in [(1,'P1',2),(35,'P2',0)]:
 for p in ('ZL3b-n.txt','IT2a-n.txt','VT0e-n.txt'):
  m=next(t for t in (src/p).read_text(encoding='latin1').splitlines() if t.startswith(f'<f114r.{n},'))
  w=re.sub(r'<[^>]*>','',m).strip().split('.')[j]
  panel[f'{p}.{n}.{j+1}']=[w,f(w)]
 assert w=='pcheos'
 for row in ev.splitlines():
  if not row.startswith(f'<f114r.{par}.{n};'):continue
  loc,text=row.split('>',1)
  words=[q for q in re.split(r'\.+',text.strip()) if q]
  if len(words)>j:
   detail=[w for w in words if w.startswith('pcheo')]
   # Historical F sometimes uses alignment pads instead of the preceding group.
   panel[loc[1:]]=[[w,f(w)] for w in detail if w in ('pcheos','pcheor')]
print(json.dumps(panel,indent=1))

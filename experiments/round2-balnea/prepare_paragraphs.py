"""Extract lengths and equality identities of paragraph boundaries from sourced transcriptions."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'structure'))
import structure as st
out={}
for src,split in [('ZL',False),('ZL',True),('IT',False),('VT',False),('RF',False)]:
 ids={}
 def marker(t):
  if not t:return 0
  if t not in ids:ids[t]=1+len(ids)
  return ids[t]
 q={f'f{i}{s}':[] for i in range(75,85) for s in 'rv'}
 for line in st.align(src,split=split,strict=True,compounds=True):
  if line.page not in q: continue
  a=q[line.page]
  if line.par or not a:a.append([0,marker(line.words[0]),0,line.no])
  a[-1][0]+=len(line.words)
  a[-1][2]=marker(line.words[-1]) if line.end else 0
 out[src+('_split' if split else '')]=q
 print(src,split,len(q),[p for p in q if not q[p]],sum(len(r) for r in q.values()),sum(not s[1] for r in q.values() for s in r),sum(not s[2] for r in q.values() for s in r))
Path('paragraphs.json').write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n')

"""One-time extraction from recorded IVTFF editions; no raw words in export."""
from pathlib import Path
import sys,json,os,hashlib
B=Path(__file__).resolve().parent
P=B.parent/'round3-starheads'
sys.path.insert(0,str(P))
from freeze_labels import layout,glyphs,desc,individual,IN,meta
f=json.loads((P/'frozen_lists.json').read_text())
groups={f'{k}.{n}':g for k,l in IN.items() if k!='f102v2' for n in l for g in ['A' if k=='f99r' else 'B' if k=='f99v' else 'C']}
assert len(groups)==12
def reduce(s):
 info=f[s]
 assert individual(s)==info
 loc,bg=layout(s)
 raw={(k,n,t):w for k,n,t,w in loc}
 def encode(k,n,t):
  w=raw[k,n,t];gs=glyphs(w)
  return [f'{k}.{n}',gs[0],hashlib.sha256(repr(gs[:2]).encode()).hexdigest()[:12],gs[-1],len(gs),bg[w]]
 out=[];match=dict(info['inside_relaxed'])
 for i,(p,n,*_) in enumerate(info['inside']):
  if f'{p}.{n}' not in groups:continue
  j=match[i]
  k,m,*_=info['plant'][j]
  out.append([groups[f'{p}.{n}'],encode(p,n,'Lc'),encode(k,m,'Lf')])
 return out
x={s:reduce(s) for s in meta}
assert [r[1][0] for r in x['ZL']]==list(groups)
(B/'compact.json').write_text(json.dumps(x,indent=1)+'\n')
(B/'transcription_sources.json').write_bytes((P/'transcription_sources.json').read_bytes())

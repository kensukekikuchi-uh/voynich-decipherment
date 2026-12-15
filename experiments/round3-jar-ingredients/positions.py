"""Export ZL locus classes and boundaries without using the glyph strings in the assignment."""
from pathlib import Path
import hashlib,os,sys,json,re
B=Path(__file__).resolve().parent
sys.path.insert(0,str(B.parent/'round3-starheads'))
from freeze_labels import source,parse,PANEL,meta
def export():
 out={}
 for line in source('ZL'):
  a=parse(line)
  if not a:continue
  k,n,sep,t,_=a
  if k not in PANEL or t=='P0': continue
  if sep=='+':continue
  if t=='Lc':
   out.setdefault(k,[]).append([n,[]])
  elif t=='Lf' and k in out:
   out[k][-1][1].append(n)
 return out
if __name__=='__main__':
 m=export()
 assert len(m)==12 and sum(len(q)for q in m.values())==36
 (B/'positions.json').write_text(json.dumps(m,indent=2)+'\n')
 (B/'transcription_sources.json').write_text(json.dumps(meta,indent=2)+'\n')
 print({k:[(n,len(z))for n,z in v] for k,v in m.items()})

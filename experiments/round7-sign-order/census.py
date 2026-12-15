"""Strict marked-sign census masking all other values."""
from fetch import path,sha,json,Path
from controls import emit
from collections import Counter
import re
files=dict(ZL='../ZL3b-n.txt',IT='../structure/IT2a-n.txt',VT='../structure/VT0e-n.txt',RF='../structure/RF1b-e.txt',GC='../calendar/GC2a-n.txt')
hashes=dict(ZL='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',IT='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',VT='e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426',RF='e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',GC='b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f')
def trans(k):
 p=Path(files[k])
 if not p.exists():p=Path(p.name)
 assert sha(p)==hashes[k],k
 for line in p.read_bytes().decode('latin1').splitlines():
  m=re.match(r'^<([^,>]+),([^>]+)>\s*(.*)$',line)
  if not m:continue
  locus,style,txt=m.groups()
  if not locus.startswith('f'):continue
  t=re.sub(r'<![^>]*>','',txt).replace('<%>','').replace('<$>','').strip()
  yield locus,style,t
def inv():
 out={}
 for k in files:
  stats={'f57v':Counter(),'f66r':Counter()};i=0;loc=[]
  for l,s,t in trans(k):
   i+=1
   if l.split('.')[0] in stats:stats[l.split('.')[0]][s]+=1
   if k!='GC' and re.search('@(169|172);',t):
    loc.append(dict(locus=l,style=s,values=re.findall('@(169|172);',t),full=t in ['@169;','@172;'],dotCount=t.count('.')))
  p=Path(files[k]);out[k]=dict(source='https://www.voynich.nu/data/'+p.name,sha256=hashes[k],loci=i,styles=stats,extendedEVA=(k!='GC'),candidate=loc)
  print(k,i,stats,loc)
 emit('census.json',out)
if __name__=='__main__':inv()

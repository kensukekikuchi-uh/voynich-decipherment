"""Retrospective, not cross-validated. No inference about the author beyond text compatibility."""
from bridge import *
import bridge
def fixed(w,mode):
 a,b=map(int,mode)
 if a:w=re.sub(r'\[([^:\]]*):[^]]*\]',r'\1',w)
 if b:w=w.replace('?','')
 return normalize(w)
if __name__=='__main__':
 out={};bridge.normalize=fixed
 for mode in ['00','10','01','11']:
  for k in files:
   t=trace(k,mode)
   out[k+mode]=dict(totals=report(t),loci={tag:z['face_hits']for tag,z in t.items()})
   print(k+mode,*report(t).values())
   if mode=='00':assert report(t)==json.load(open('source_counts.json'))['report'][k+'-source']
 dump('diagnostic.json',out)


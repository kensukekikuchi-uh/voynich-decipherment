"""Does training-word frequency alone account for the sparse-window calibration?"""
from common import *
import macer,pairs,numpy as np
from bisect import bisect_right
def comparison(control,target,vocab,two,bins):
 def sig(seq):
  return tuple(bisect_right(bins,vocab[w])for w in seq)
 blocks=list(macer.chunks(target,vocab,False));need={len(s)for s in blocks}
 hist=defaultdict(Counter)
 for long in macer.chunks(control,vocab,False):
  for n in need:
   for j in range(len(long)-n+1):
    seq=long[j:j+n];hist[sig(seq)][macer.paircounts(seq,two)]+=1
 p=np.array([1.]);supported=obs=0;ws=[]
 for seq in blocks:
  d=hist[sig(seq)]
  if not d:continue
  supported+=len(seq)-1;obs+=macer.paircounts(seq,two);ws.append(d.total())
  p=np.convolve(p,np.array([d[k]/d.total()for k in range(len(seq))]))
 assert abs(p.sum()-1)<1e-9
 q=lambda v:int(np.searchsorted(p.cumsum(),v))
 possible=sum(len(s)-1 for s in blocks)
 return dict(blocks=len(blocks),supported_blocks=len(ws),min_donor=min(ws,default=None),one_donor=ws.count(1),supported_pairs=supported,possible_pairs=possible,enough=supported>=.8*possible,observed=obs,macer_mean=round(float(p@np.arange(len(p))),6),macer_lo=q(.025),macer_hi=q(.975),macer_le_observed=float(p[:obs+1].sum()))
def main():
 c=macer.macer();a,two=pairs.corpus(False)
 outputs={}
 for name,bins in [('fine',[3,10,30,100,300,1000]),('coarse',[11,101]),('plain',[])]:
  for q,ed in authored().items():
   d=comparison(c,pairs.clean_edition(ed),a,two,bins)
   if name=='plain':
    g=json.loads(Path('macer.json').read_text())['literal'][q]['plain'];assert all(d[k]==v for k,v in g.items())
   outputs[q+'.'+name]=d
   print(q,name,d)
 out('frequency.json',outputs)
if __name__=='__main__':main()


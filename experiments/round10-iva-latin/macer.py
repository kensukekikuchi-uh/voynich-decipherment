"""Separate topical calibration, not a new reading."""
import html
import statistics
import key,pairs,numpy as np
from common import *
def macer():
 s=(D/'macer.html').read_text()
 blocks=re.findall('<div class="poem">(.*?)</div>',s,re.S)
 assert len(blocks)==77 and 'oldid=272959'in s
 result=[]
 for b in blocks:
  for row in re.split(r'<br\s*/?>',b):
   st=html.unescape(re.sub('<[^>]+>','',re.sub('<span.*?</span>','',row)))
   items=re.findall(r'[^\W\d_]+|[^\w\s]',st)
   if items:result.append([canon(v)for v in items])
 return result
def calibrate_key(rows):
 a,m,t,_=dictionaries();v=Counter(x for row in rows for x in row if x);enc=key.makepos(v)
 values=[];recover=Counter()
 tree=key.trie(a,m)
 u=[(key.units(w),len(true))for w,true in enc.items()]
 for z,truths in enc.items():
  known=key.expand(key.units(z),key.canonk(key.K0)) & a.keys()
  for truth in truths:
   recover['none' if not known else ('one_'if len(known)==1 else 'many_')+('correct'if truth in known else 'wrong')]+=1
 for name,k in key.allkeys():
  choices=key.canonk(k)
  hits=[(key.lookup(u0,choices,tree)[0],wt)for u0,wt in u]
  values.append((sum(wt for n,wt in hits if n==1),sum(wt for n,wt in hits if n>0)))
 o={'all_types':len(v),'all_tokens':v.total(),'codes':len(enc),'encodable_types':sum(recover.values()),'found':dict(recover)}
 for c,name in enumerate(['one','any']):
  a0=values[0][c];others=[v[c]for v in values[1:]]
  o[name]=dict(observed=a0,ge=1+sum(t>=a0 for t in others),false_median=statistics.median(others),best_false=max(others),total=len(values))
 return o
def chunks(rows,vocab,noet):
 for row in rows:
  if noet:row=[w for w in row if w!='et']
  for valid,g in itertools.groupby(row,key=lambda w:w in vocab):
   if valid:
    words=list(g)
    if len(words)>1:yield words
def paircounts(seq,two):
 return sum((x,y)in two for x,y in zip(seq,seq[1:]))
def convolution(control,target,vocab,two,noet,matchlen):
 # Slot-weighted sampling from actual text, not type weighting. Drop and report
 # unsupported windows; no joining across punctuation, no fallback match.
 def group(seq):return tuple(len(w)>=4 for w in seq) if matchlen else len(seq)
 blocks=list(chunks(target,vocab,noet));need={len(s)for s in blocks}
 hist=defaultdict(Counter)
 for long in chunks(control,vocab,noet):
  for n in need:
   for j in range(len(long)-n+1):
    seq=long[j:j+n];hist[group(seq)][paircounts(seq,two)]+=1
 p=np.array([1.]);supported=obs=candidates=used=0
 for seq in blocks:
  d=hist[group(seq)]
  if not d:continue
  used+=1;candidates+=d.total();supported+=len(seq)-1;obs+=paircounts(seq,two)
  p=np.convolve(p,np.array([d[k]/d.total()for k in range(len(seq))]))
 assert abs(1-p.sum())<1e-10
 q=lambda v:int(np.searchsorted(p.cumsum(),v))
 possible=sum(len(s)-1 for s in blocks)
 return dict(blocks=len(blocks),supported_blocks=used,supported_pairs=supported,possible_pairs=possible,enough=supported>=.8*possible,observed=obs,macer_mean=round(float(p@np.arange(len(p))),6),macer_lo=q(.025),macer_hi=q(.975),macer_le_observed=float(p[:obs+1].sum()))
def main():
 c=macer();ans={'source':{'sha256_file':sha(D/'macer.html'),'url':'https://la.wikisource.org/wiki/De_viribus_herbarum','oldid':272959,'passages':77,'rows':len(c)},'control_key':calibrate_key(c)}
 print(ans,flush=True)
 rng=np.random.default_rng(24683);auth=authored()
 for noet in (False,True):
  a,two=pairs.corpus(noet)
  x={'full':pairs.assess(c,a,two,rng,noet)}
  for label,ed in auth.items():
   x[label]={}
   for ln in (False,True):
    x[label]['length_bins' if ln else 'plain']=convolution(c,pairs.clean_edition(ed),a,two,noet,ln)
  ans['no_et'if noet else 'literal']=x;print(noet,x,flush=True)
 out('macer.json',ans)
if __name__=='__main__':main()


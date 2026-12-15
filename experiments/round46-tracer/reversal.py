"""P3: matched empirical entropy, excluding untranscribed material."""
from markers import *
from math import log2
from itertools import pairwise
def entropy(c):
 t=sum(c.values())
 return -sum(n/t*log2(n/t)for n in sorted(c.values())if n)
def stats(seq):
 cnt=Counter();nexts=Counter()
 for s in seq:
  cnt.update(s)
  nexts.update(pairwise(s))
 left,right=Counter(),Counter()
 for (a,b),n in nexts.items():
  left[a]+=n;right[b]+=n
 return dict(units=cnt.total(),alphabet=len(cnt),blocks=len(seq),pairs=nexts.total(),
   H0=entropy(cnt),Hpair=entropy(nexts),left=entropy(left),right=entropy(right),
   H1=entropy(nexts)-entropy(left),counts=cnt,trans=nexts)
def audit(seq):
 f=stats(seq);r=stats([s[::-1]for s in reversed(seq)])
 assert f['counts']==r['counts'] and f['H0']==r['H0']
 assert Counter({(b,a):n for (a,b),n in f['trans'].items()})==r['trans']
 assert f['Hpair']==r['Hpair'] and f['left']==r['right'] and f['right']==r['left']
 assert abs((f['H1']-r['H1'])-(f['right']-f['left']))<1e-12
 out={k:v for k,v in f.items()if k not in ('counts','trans')}
 out.update(H0_rev=r['H0'],H1_rev=r['H1'],zero_drop=f['H0']-r['H0'],first_drop=f['H1']-r['H1'],boundary=f['right']-f['left'])
 return {k:round(v,12)if isinstance(v,float)else v for k,v in out.items()}
def rows_data(version,section,unit):
 data=[r for r in rawrows(version) if (r['I']==section or section=='all')and (r['kind']==unit or unit=='all')]
 # alphabetic runs only; e.g. k?y contains the observed k and y. Omit wholly unknown groups.
 seq=[[''.join(re.findall('[a-z]+',w))for w in linewords(r['raw'])]for r in data]
 seq=[[w for w in words if w]for words in seq]
 linked=[''.join(w)for w in seq if w];space=[' '.join(w)for w in seq if w]
 stream=''.join(linked);tokens=[s for w in seq for s in w]
 assert ''.join(tokens)==stream
 merged=stream.translate(str.maketrans({c:'V'for c in 'aeiouy'}))
 return dict(rows=len(data),pages=len(set(r['page']for r in data)),continuous=audit([stream]),reset_row=audit(linked),reset_token=audit(tokens),
  reset_row_space=audit(space),continuous_space=audit([' '.join(space)]),H0_drop_6_symbols_to_one=round(entropy(Counter(stream))-entropy(Counter(merged)),12))
if __name__=='__main__':
 out={':'.join([v,s,g]):rows_data(v,s,g)for v in ['IT','ZL']for s in ['P','all']for g in ['P0','all']}
 out['toy']=audit(['aabc'])
 assert out['toy']['first_drop']>.5 and out['IT:P:P0']['H0_drop_6_symbols_to_one']>.5
 dump('reversal.json',out)
 for k,d in out.items():
  if k=='toy':print(k,d);continue
  print(k,d['pages'],d['rows'],d['continuous']['units'],d['continuous']['H0'],*(d[q]['first_drop']for q in ('continuous','reset_row','reset_token','reset_row_space','continuous_space')))


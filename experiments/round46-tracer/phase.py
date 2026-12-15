"""Pagewise conditional rotations, distinct from within-line rotations."""
from markers import *
def score(rows,which):
 n=len(rows);m=[i for i,r in enumerate(rows)if r['star']]
 def t(off):
  stars={(i+off)%n for i in m}
  near=set(j for k in stars for j in (k-1,k,k+1)if 0<=j<n)
  total=0
  for i,r in enumerate(rows):
   if i not in (near if which.startswith("near_")else stars):continue
   mode=which.split('_')[-1]
   if mode=='tags':total+=r['tag'];continue
   for j,w in r['markers']:
    total+=int(mode=='all'or j==1 or (mode=='edges'and j==r['n']))
  return total
 return t(0),Counter(t(k)for k in range(n))
def survey(detail):
 out={}
 for mode in ['near_edges','near_all','same_edges','same_first','same_tags','near_tags']:
  allc=[score(v['detail'],mode)for v in detail.values()]
  out[mode]=convolution([k for j,k in allc],sum(j for j,k in allc))
 return out
def upper(detail,mode):
 # At most the number of unmatched stars on the relevant face. An arbitrary row may be assigned to each,
 # even if it violates the spacing rule. Saturation counts distinct markers; never double count the same marker.
 total=0;all_scores={}
 for f,v in detail.items():
  a=v['detail'];n=len(a);m={i for i,r in enumerate(a)if r['star']};k=v['total_stars']-len(m)
  best=-1;place=None;actual=0
  def t(z):
   inds=(m|set(z))
   if mode.startswith('near'):inds=set(j for i in inds for j in (i-1,i,i+1)if 0<=j<n)
   return sum(1 for i in inds for j,w in a[i]['markers'] if mode.endswith('all') or j==1 or (mode.endswith('edges')and j==a[i]['n']))
  actual=t([])
  for z in itertools.combinations(sorted(set(range(n))-m),k):
   y=t(z)
   if y>best:best=y;place=[a[i]['locus']for i in z]
  assert best>=actual
  total+=best;all_scores[f]=dict(k=k,original=actual,upper=best,example=place)
 return dict(upper=total,faces=all_scores)
if __name__=='__main__':
 m=json.load(open('markers.json'))['physical'];detail=m['page_data']
 v=survey(detail);u={q:upper(detail,q)for q in ('near_edges','near_all','same_edges','same_first')}
 assert v['near_edges']['obs']==m['observations']['counts']['either_edge_near_star']
 print({q:[z['obs'],z['expected'],z['p_ge']]for q,z in v.items()})
 print({q:d['upper']for q,d in u.items()})
 dump('phase.json',dict(rotations=v,unmatched_upper=u))


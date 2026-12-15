"""Which of the exact photo comparisons are contrasts in each edition? A descriptive overlap only."""
from score import *
def main():
 T={w:ink.parse(triples.source(V[w]))for w in ('ZL','IT')}
 by=defaultdict(lambda:[[],[]])
 for f,z in zip(read('vo-prediction'),read('outcomes'),strict=True):
  assert z['loc']==f['loc'];q=z['status']
  if q not in ('wide','narrow'):continue
  p,j=z['loc'].split(':');j=int(j)
  d={}
  for name,t in T.items():
   if p not in t:continue
   l=t[p];s=f['word']
   if name=='IT':
    m=[i for i in range(len(l.letters)-7)if l.letters[i:i+8]==s and ink.FIGURE not in l.mark[i:i+7]]
    if len(m)!=1:continue
    i=m[0]+3
   else:i=j
   assert s==l.letters[i-3:i+5]
   if l.mark[i] in (0,1):d[name]=l.mark[i]
  by[f['block'],f['cx']][int(q=='wide')].append((d,z['loc'],f,z))
 counts={k:Counter()for k in T};n=0;example=None;opposing=None
 for k,(a,b)in sorted(by.items()):
  for left,right in itertools.product(a,b):
   n+=1
   for name in T:
    if name not in left[0]or name not in right[0]:label='unknown'
    else:label=''.join(str(v[0][name])for v in (left,right))
    counts[name][label]+=1
   # Freeze first unambiguous counterexample to "both editions divide here means a wide gap".
   if example is None and all(z[0].get(w)==1 for z in(left,right)for w in T):example=(left,right)
   if opposing is None and all(left[0].get(w)==0 and right[0].get(w)==1 for w in T):opposing=(left,right)
 assert n==json.loads((BASE/'scores.json').read_text())['all']['n_pairs']
 d=dict(verdicts=counts,same_edition_cut=example,different_edition_cut=opposing)
 dumps(BASE/'paircheck.json',d);print(n,counts)
if __name__=='__main__':main()

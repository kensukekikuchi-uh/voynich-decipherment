"""Descriptive decomposition after the locked test. No alternative scores."""
from support import *
from Greek_controls import words,inverse
from itertools import product
import random
def trigger(w):
 assert w.endswith('hy')
 if w.endswith('chy'):return 'chy'
 if w.endswith('shy'):return 'sh+y'
 if len(w)>=4 and w[-4]=='c' and w[-3] in 'ktfp':return 'c_th+y (t,k,p,f)'
 return 'hy'
def counts(xs):
 c=Counter()
 for w in xs:
  if not w.endswith('hy'):continue
  lab=trigger(w);g=decode(w,True);last=score(g)[1]
  if lab=='hy':assert g.endswith('ΗΣ') and last
  if lab=='chy':assert g.endswith('Ψ')
  if lab=='sh+y':assert g.endswith('ΧΣ') and not last
  if lab.startswith('c_'):assert g[-2] in 'ΞΨΦΓ' and g.endswith('Σ') and not last
  c[lab]+=1;c[(lab,'legal')]+=last
 return {k:[c[k],c[(k,'legal')]] for k in c if isinstance(k,str)}
def test():
 matched=corpora()['matched']
 pages=defaultdict(list)
 for f,w in matched:pages[f].append(w)
 before=counts(w for f,w in matched)
 rs=[]
 for draw in range(128):
  rng=random.Random(int(sha256(f'Nereus prefix v1:2:{draw}'.encode()).hexdigest(),16))
  hy=[]
  for f,ws in pages.items():
   letters=list(''.join(w[:max(0,len(w)-2)] for w in ws));rng.shuffle(letters)
   wstr=''.join(letters);j=0
   for w in ws:
    k=max(0,len(w)-2)
    if w.endswith('hy'):hy.append(wstr[j:j+k]+'hy')
    j+=k
  classified=counts(hy)
  rs.append([classified['hy'][0],sum(v[1] for v in classified.values())])
 total_hy=sum(v[0] for v in before.values());legal_hy=sum(v[1] for v in before.values())
 assert all(total_hy>=v[1]>=v[0] for v in rs)
 runs=json.loads(Path('permutations.json').read_text())['b']['2']['draws']
 assert all(k[1]<=r[1] for r,k in zip(runs,rs))
 st={'hy_count_legal_by_case':before,'n_hy':total_hy,'legal_hy_original':legal_hy,
 'legal_hy_minmax': [min(v[1] for v in rs),max(v[1] for v in rs)],
 'intact_hy_minmax':[min(v[0] for v in rs),max(v[0] for v in rs)],
 'gain_total_minmax':[min(r[1] for r in runs)-30795,max(r[1] for r in runs)-30795],
 'gain_excluding_hy_minmax':[fun(r[1]-k[1] for k,r in zip(rs,runs))-(30795-legal_hy) for fun in (min,max)],
 'each_draw_intact_hy_then_legal_hy':rs}
 # The same opening provides a positive clause and an exact counterexample.
 ws,_=words('bww-ao')
 assert ws[:5]==['ΠΕΡΙ','ΜΕΝ','ΤΗΣ','ΙΕΡΗΣ','ΝΟΥΣΟΥ']
 assert ws[9:12]==['ΤΙ','ΜΟΙ','ΔΟΚΕΕΙ']
 xs=['chrek','prs','qhy','krehy','sidyid']
 assert [decode(x,True) for x in xs]==ws[:5]
 opts=[inverse(w,True) for w in ws[:5]]
 assert all(n==len(ex)for n,ex in opts)
 complete=list(product(*(ex for _,ex in opts)))
 assert len(complete)==12
 for xx in complete:assert [decode(x,True) for x in xx]==ws[:5]
 assert inverse(ws[11],True)[0]==0
 assert all(inverse(w,True)[0]>0 for w in ws[:11])
 st['Greek_examples']={'positive':ws[:5],'num_full_preimages':len(complete),'one_constructed_surface':xs,
     'negative':ws[9:12],'individual_preimages':[inverse(y,True)[0]for y in ws[9:12]]}
 return st
if __name__=='__main__':
 st=test();save('why.json',st);print({k:v for k,v in st.items() if not k.startswith('each_draw')})


"""Match letter readings, not proposed modern translations. No reinterpretation by modern semantics."""
import fitz
from chart import *
from functools import lru_cache
def readers():
 doc=fitz.open(D/'asgarov.pdf');r=[]
 for p in list(doc)[4:8]:
  for b in p.get_text('blocks'):
   if 'ATA:' in b[4]and'MBA:' in b[4]:
    t=' '.join(b[4].split());r.append([t.split('ATA:')[1].split('MBA:')[0].strip(),t.split('MBA:')[1].split('Transcription:')[0].strip()])
 assert len(r)==11
 return r
def variants(x):
 # Final ATA line contains a two-item alternative separated by ' / '. Handle before tokenization.
 if ' / ' in x:
  assert x=='Iyarap ilgü / yarap lgu orak / örek'
  x='Iyarapilgü/yaraplgu orak/örek'
 q=norm(x).replace(',','').replace('-',' ')
 assert not re.search('[^a-zçğ/ ]',q),q
 return sorted({''.join(ys)for ys in itertools.product(*[tuple(x for x in a.split('/') if x) for a in q.split()])})
def best(words,lines):
 # Ordered substring packing DP: at equal # matches, an earlier end weakly dominates any later one.
 groups=[choices(s) for s in words]
 subset=[]
 for line in lines:
  states={0:(0,[])}
  for j,g in enumerate(groups):
   for n,(p,t) in sorted(states.items(),reverse=True):
    for u in g:
     i=line.find(u,p)
     if i!=-1 and (n+1 not in states or i+len(u)<states[n+1][0]):
      states[n+1]=(i+len(u),t+[j])
  subset=max(subset,states[max(states)][1],key=len)
 possible=[j for j,g in enumerate(groups) if any(v in s for v in g for s in lines)]
 assert set(subset)<=set(possible)
 return dict(n=len(subset),any_n=len(possible),miss=[j+1 for j in range(len(words))if j not in possible],path=[a+1 for a in subset])
def measure(src,labels,keys):
 blocks=f33(keys,src)
 words=[[s for s in block if atomise(s)] for block in blocks]
 n=len(words);ids=range(n)
 pairs=[[best(W,L)for L in labels] for W in words]
 true=[pairs[i][i] for i in ids];M=[[x['n']for x in row]for row in pairs]
 t=sum(x['n']for x in true)
 pack=dict(total=sum(map(len,blocks)),eligible=sum(map(len,words)),eligible_by_line=list(map(len,words)),substring_upper_bound=sum(x['any_n']for x in true),ordered=t,matrix=M,matched_rows=true,n_variants_per_line=list(map(len,labels)))
 if n==8:
  perm=collections.Counter(sum(M[i][j] for i,j in enumerate(p)) for p in itertools.permutations(ids))
  pack.update(perm_mean=round(sum(k*v for k,v in perm.items())/40320,3),n_ge=sum(v for k,v in perm.items() if k>=t),n_perm=sum(perm.values()),n_second=sorted(perm)[-2],perm_frequency=perm)
 return pack
def run():
 reg={}
 for j,label in enumerate(['ATA','MBA']):
  lines=[variants(t[j]) for t in readers()]
  print(label,[len(l) for l in lines])
  for src in ('ZL','agreed','IT'):
   for ks,name in ((range(1,4),'seen'),(range(4,12),'held')):
    z=measure(src,lines[ks[0]-1:ks[-1]],ks);reg[label+'_'+src+'_'+name]=z
    print(src,name,z['total'],z['eligible'],z['ordered'],z['substring_upper_bound'],z.get('perm_mean'),z.get('n_ge'))
    if src=='ZL' and name=='held':
     print([[i,[s for s in w if atomise(s)][k-1]]for i,(row,w)in enumerate(zip(z['matched_rows'],f33(ks,src)),start=4)for k in row['miss']])
 writeobj('readings.json',reg)
if __name__=='__main__':run()

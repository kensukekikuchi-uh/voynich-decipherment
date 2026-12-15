"""Zodiac label duplication, panel cross-references, angular tests; see PROTOCOL.md."""
from anchors import *
from functools import lru_cache
import numpy as np
def clock():
 out={}
 for k in PATH['ZL'].read_text('latin-1').splitlines():
  m=re.match(r'^<([^. >]+\.\d+),.(..)>\s*<!(\d+):(\d+)',k)
  if m:out[m[1]]=(int(m[3])*60+int(m[4]))/720
 return out
def keys(L,f,kind):
 return [k for k,d in L.items() if d['page']==f and d['kind']==kind]
def dupes(vs,angles):
 P=panels(vs['ZL']); pairs=[]
 for f in folio:
  for bi,layer in enumerate(P[f]):
   for a,b in itertools.combinations(layer,2):
    words=[X[k]['raw'] for X in vs.values() for k in (a,b)]
    if len(set(words))==1 and words[0].isalpha():pairs.append(dict(folio=f,band=bi+1,first=a,second=b,times=[round(angles[k]*720) for k in (a,b)],reading=words[0]))
 return pairs
def overlap(L,mode):
 if mode=='signs':
  subsets=[[f for f in folio if folio[f]==s] for s in [11]+list(range(9))]
 else:subsets=[[f] for f in folio]
 occurrences=[]; mats=[]
 ls=[[k for f in fs for k in keys(L,f,'Lz')] for fs in subsets]
 ts=[[(k,w) for f in fs for k in keys(L,f,'Cc') for w in L[k]['words']] for fs in subsets]
 assert sum(map(len,ls))==299
 for i,loci in enumerate(ls):
  row=[]
  for j,t in enumerate(ts):
   which={w for k,w in t}
   found=[label for label in loci if L[label]['join'] in which]
   if i==j:
    for lab in found:
     occurrences.append(dict(label=lab,value=L[lab]['join'],locations=[k for k,w in t if L[lab]['join']==w]))
   row.append(len(found))
  mats.append(row)
 left=len(ls)
 @lru_cache(None)
 def perm_dist(mask):
  # mask identifies columns already taken; next row is determined by mask.
  i=mask.bit_count()
  if i==left:return collections.Counter({0:1})
  c=collections.Counter()
  for j in range(left):
   if (1<<j)&mask:continue
   if mode=='matched' and ((len(ls[i])==15)!=(len(ls[j])==15)):continue
   for v,n in perm_dist(mask+(1<<j)).items():c[mats[i][j]+v]+=n
  return c
 dist=perm_dist(0);N=sum(dist.values());good=len(occurrences)
 assert good==sum(mats[i][i] for i in range(left))
 assert N== (math.factorial(4)*math.factorial(8) if mode=='matched' else math.factorial(left))
 return dict(grouping=subsets,observed=good,expected=sum(k*n for k,n in dist.items())/N,
   p_ge=sum(n for k,n in dist.items() if k>=good)/N,permutations=N,matches=occurrences,matrix=mats,distribution=dist)
def g(r):
 s='^'+r+'$'
 return {s[i:i+n] for n in (1,2,3) for i in range(len(s)-n+1)}
def matrix(x,y,metric):
 if metric=='eq':return np.equal.outer(x,y).astype(float)
 return np.array([[len(p&q)/math.sqrt(len(p)*len(q)) for q in map(g,y)] for p in map(g,x)])
def clock_text(L,k,method,ang,direction):
 W=L[k]['words']
 total=np.array([len(re.sub('ckh|cth|cph|cfh|sh|ch','X',w))+1 if method=='width' else 1 for w in W])
 return W,ang[k]+direction*(np.cumsum(total)-total*.5)/total.sum()
def adjacent(L,ang):
 for f,p in panels(L).items():
  cc=keys(L,f,'Cc')
  for q in p:
   if len(q)==1 or L[q[0]]['n']<L[cc[0]]['n']:continue
   assert all(k in ang for k in q)
   lower=[k for k in cc if L[k]['n']<L[q[0]]['n']]
   higher=[k for k in cc if L[k]['n']>L[q[-1]]['n']]
   yield f,q,lower[-1:]+higher[:1]
def scores(L,ang,method,direction,metric,inject=False):
 data=[]
 for f,q,near in adjacent(L,ang):
  a=np.array([ang[k] for k in q])
  words=[L[k]['join'] for k in q]
  if inject:
   W,b=clock_text(L,near[0],'width',ang,1)
   words=[W[np.argmax(np.cos(2*math.pi*(a[i]-b)))] if i%4==0 else w for i,w in enumerate(words)]
  ds=np.zeros(len(q))
  for k in near:
   W,b=clock_text(L,k,method,ang,direction)
   A=matrix(words,W,metric)
   C=np.cos(2*math.pi*(a[:,None]-b[None,:]))
   # Independent ring rotations preserve all label and word frequencies.
   ds+=np.array([(np.roll(A,shift,axis=0)*C).sum() for shift in range(len(q))])/len(near)
  data.append((f,q[0],len(q),ds))
 return data
def check(data):
 # The test sample has closed rings 20,10,16,10,16,10. Enumerate all
 # 5,120,000 permutations exactly with meet-in-the-middle.
 test=[x for x in data if folio[x[0]] in numbers[6:]]
 train=[x for x in data if folio[x[0]] in numbers[:6]]
 assert [n for f,k,n,ds in test]==[20,10,16,10,16,10]
 def conv(xs):
  r=np.array([0.])
  for f,k,n,ds in xs:r=(ds[:,None]+r[None,:]).ravel()
  return np.sort(r)
 a=conv(test[:3]);b=conv(test[3:])
 true=sum(x[-1][0] for x in test)
 n=len(a)*len(b); k=int(sum(len(b)-np.searchsorted(b,true-a-1e-10)))
 return dict(observed=true,expected=float(a.mean()+b.mean()),sd=float(np.hypot(a.std(),b.std())),p_ge=k/n,bonf_8=min(1.,8*k/n),N=n,per_ring=[dict(folio=f,start=k,size=n,score=ds[0],expected=ds.mean()) for f,k,n,ds in data],train_excess=sum(ds[0]-ds.mean() for f,k,n,ds in train),test_excess=true-a.mean()-b.mean())
def run():
 vs={k:read(k) for k in PATH};ang=clock()
 out={'repeat_same_band':dupes(vs,ang),'panel_overlap':{},'clock':{},'positive_control':{}}
 print(out['repeat_same_band'])
 for v,L in vs.items():
  out['panel_overlap'][v]={}
  for mode in ['all','matched','signs']:
   x=overlap(L,mode);out['panel_overlap'][v][mode]=x
   print(v,mode,x['observed'],round(x['expected'],2),round(x['p_ge'],4))
  out['clock'][v]={}
  for method,direction,metric in itertools.product(['equal','width'],[1,-1],['eq','ngram']):
   test=check(scores(L,ang,method,direction,metric))
   out['clock'][v][f'{method}_{direction}_{metric}']=test
   print(v,method,direction,metric,'train/test excess, p',*[round(test[k],4) for k in ('train_excess','test_excess','p_ge')])
 for metric in ['eq','ngram']:
  test=check(scores(vs['ZL'],ang,'width',1,metric,True))
  out['positive_control'][metric]=test
  print('planted',metric,test['p_ge'])
 (BASE/'rings.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run()

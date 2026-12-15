"""Post-primary diagnostic only: a glossary with frequencies and no words; sensitivity to known prevalence."""
from data import *
from scipy.sparse import csr_matrix
from score import nulls
def test(secs):
 train=Counter(k for _,row in sample('BS',secs)for k,w in row)
 common=set(sorted(train,key=lambda k:(-train[k],k))[:len(core)])
 assert len(common)==538
 rows=sample('HP',secs)
 lens=np.array([len(row)for label,row in rows])
 labels=sorted({c for label,row in rows for c,w in row})
 ii={v:i for i,v in enumerate(labels)}
 observed=np.array([w in core for w in labels],dtype=np.int32)
 aa=[i for i,(label,row) in enumerate(rows) for _ in row]
 bb=[ii[c] for _,row in rows for c,w in row]
 matrix=csr_matrix((np.ones(len(aa)),(aa,bb)),shape=(len(rows),len(labels)))
 count=np.asarray(matrix.sum(axis=0)).ravel().astype(int)
 def effect(mask):
  values=matrix@mask
  return dict(keys_on_test=int(mask.sum()),covered=int(values.sum()),coverage=float(values.sum()/lens.sum()),rho=float(np.corrcoef(lens,values/lens)[0,1]))
 curr=effect(observed);base=effect(np.array([k in common for k in labels],dtype=int))
 # Use exact frequency strata to fix the number of represented codes and of represented tokens in HP.
 strata=defaultdict(list)
 for i,n in enumerate(count):strata[n].append(i)
 mutable=[v for k,v in sorted(strata.items()) if len(set(observed[v]))>=2]
 perm=9999;rng=np.random.default_rng(24752243)
 z=np.zeros(perm)
 for j in range(0,perm,75):
  mats=np.tile(observed[:,None],(1,min(75,perm-j)))
  for v in mutable:mats[v,:]=rng.permuted(mats[v,:],axis=0)
  assert np.all(mats.sum(axis=0)==curr['keys_on_test']) and np.all(count@mats==curr['covered'])
  t=(matrix@mats)/lens[:,None];t-=t.mean(axis=0);a=lens-lens.mean()
  z[j:j+t.shape[1]]=(a@t)/(np.sqrt((t*t).sum(axis=0))*np.linalg.norm(a))
 match=dict(permutations=perm,mutable_classes=len(mutable),mutable_codes=sum(map(len,mutable)),mutable_tokens=sum(sum(int(count[i])for i in v) for v in mutable),
            mean=float(z.mean()),sd=float(z.std()),p_greater=(1+int((z>=curr['rho']).sum()))/(perm+1),
            q01_q50_q99=np.quantile(z,[.01,.5,.99]).tolist(),ge=int((z>=curr['rho']).sum()))
 return dict(BS_types=len(train),overlap=len(core&common),list_sha256=sha(str(sorted(common))),HP_types=len(labels),HP_tokens=int(lens.sum()),published=curr,no_meaning=base,HP_exact_frequency=match)
if __name__=='__main__':
 doc={k:test(m) for k,m in [('parallel',mapped),('ivtff',sections)]}
 print(doc)
 with open('frequency.json','w')as f:json.dump(doc,f,sort_keys=True,indent=2)


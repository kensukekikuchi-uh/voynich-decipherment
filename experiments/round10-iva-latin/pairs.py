"""Fixed author 2025 transcript and positive Latin: seen training bigrams vs within-row permutations."""
from common import *
import numpy as np
N=1999;SEED=24680
def clean_edition(edition,squeeze=False):
 return [[canon(w.replace(' ','') if squeeze else w)for w in words]for tag,words in sorted(edition.items())]
def pairs(row):
 for x,y in zip(row,row[1:]):
  if x and y:yield (x,y)
def corpus(noet):
 dictionary=Counter();two=Counter()
 for n in UD:
  for row in udrows(n,'train'):
   if noet:row=[x for x in row if x!='et']
   dictionary.update(x for x in row if x)
   two.update(pairs(row))
 return dictionary,two
def eligible(rows,vocab,adj,noet):
 if noet:rows=[[w for w in row if w!='et']for row in rows]
 tokens=Counter(w for row in rows for w in row if w);meta={}
 for l in (1,3):
  types=Counter({w:c for w,c in tokens.items() if len(w)>=l})
  meta['len_ge_'+str(l)]={'types':len(types),'tokens':types.total(),'attested_types':sum(w in vocab for w in types),'attested_tokens':sum(n for w,n in types.items()if w in vocab)}
 meta['rows']=len(rows);meta['slots']=sum(map(len,rows));meta['unread_slots']=meta['slots']-tokens.total()
 meta['adjacent']=sum(1 for row in rows for x,y in pairs(row))
 meta['both_known']=sum(1 for row in rows for x,y in pairs(row) if x in vocab and y in vocab)
 meta['both_known_as_pair']=sum(1 for row in rows for x,y in pairs(row)if(x,y)in adj)
 meta['distinct_known_pairs']=len({(x,y)for row in rows for x,y in pairs(row)if(x,y)in adj})
 return rows,meta
def null(rows,two,rng):
 # Compute a candidate pair matrix for each row. Only shuffle real words among real
 # slots, so an unread slot remains a barrier. Omit rows whose contribution is always zero.
 local=[];full=0;nonzero=0
 for row in rows:
  words=[w for w in row if w];n=len(words)
  if n<2:continue
  idx=[i for i,w in enumerate(row)if w]
  eligible=[j for j in range(n-1)if idx[j]+1==idx[j+1]]
  if not eligible:continue
  mat=np.array([a!=b and (x,y)in two for a,x in enumerate(words)for b,y in enumerate(words)],dtype=np.uint8)
  if not np.any(mat):continue
  full+=int(sum(mat[n*j+j+1]for j in eligible));nonzero+=1
  local.append((n,mat,eligible))
 # Exact expectation from sampling distinct slots uniformly within each row;
 # simulated null counts must be close; use looser tolerance below for sparse cases.
 exact=sum(float(m.sum())*len(e)/(n*(n-1)) for n,m,e in local)
 results=np.zeros(N,dtype=np.int32)
 for n,mat,eligible in local:
  # uniform random rankings over continuous draws; all words remain in same row
  perm=rng.random((N,n)).argsort(axis=1)
  if len(eligible)==n-1:ix=n*perm[:,:-1]+perm[:,1:]
  else:ix=n*perm[:,eligible]+perm[:,np.array(eligible)+1]
  results+=mat[ix].sum(axis=1,dtype=np.int32)
 s=float(results.std(ddof=1))
 assert abs(float(results.mean())-exact)<max(0.01,6*s/(N**.5))
 return dict(observed=full,eligible_rows=nonzero,exact_mean=round(exact,6),permutations=N,mean=round(float(results.mean()),6),sd=round(s,6),lo=int(np.quantile(results,.025)),hi=int(np.quantile(results,.975)),n_ge=int(np.sum(results>=full)),p_plus_1=(1+int(np.sum(results>=full)))/(N+1))
def assess(rows,vocab,adj,rng,noet=False):
 rows,data=eligible(rows,vocab,adj,noet)
 data['null']=null(rows,adj,rng);assert data['both_known_as_pair']==data['null']['observed']
 return data
def main():
 editions=authored();rng=np.random.default_rng(SEED)
 outd={'seed':SEED,'variants':{}}
 for noet in (False,True):
  vocab,adj=corpus(noet)
  datasets={}
  for q,ed in editions.items():
   for sq in ((False,True) if not noet else (False,)):
    datasets[q+('.collapse' if sq else'')]=clean_edition(ed,squeeze=sq)
  datasets['Latin']=list(itertools.chain.from_iterable(udrows(n,'test')for n in UD))
  output={}
  for key,rows in datasets.items():
   d=assess(rows,vocab,adj,rng,noet);output[key]=d
   print(key,noet,d['len_ge_3'],[d[k]for k in ('adjacent','both_known','both_known_as_pair')],d['null'],flush=True)
  outd['variants']['no_et' if noet else 'literal']={'vocabulary':len(vocab),'distinct_pairs':len(adj),'samples':output}
 out('adjacency.json',outd)
if __name__=='__main__':main()


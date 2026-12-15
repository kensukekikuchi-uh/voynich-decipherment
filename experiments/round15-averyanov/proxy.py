"""Public proxy statistics plus frequency-conditioned and positional tests."""
from grid import *
from random import Random
from math import comb
from itertools import combinations
from statistics import mean,median
def pairs(a):
 return sum(v*(v-1)//2 for v in Counter(a).values())
def cats(allrings):
 b=h=t=n=0
 for row in allrings:
  a=[p for p in row if p]
  b+=pairs(a);h+=pairs([p[0]for p in a]);t+=pairs([p[1]for p in a]);n+=comb(len(a),2)
 return dict(both=b,head=h,tail=t,pre_only=h-b,suf_only=t-b,one=h+t-2*b,comparable=n)
def pooled(seq,rng,trim):
 words=list(seq.values())
 rings=[[parts(w,trim) for w in row] for row in words]
 obs=cats(rings);alllabels=sum(map(len,words));pool=[p for row in rings for p in row]
 tests={k:[]for k in ('pool','in_face','fixed_margins')}
 strata=defaultdict(list)
 for i,row in enumerate(words):
  for j,w in enumerate(row):
   if rings[i][j]:strata[i,w.startswith('o'),len(glyphs(w))].append(j)
 local=Random(3401)
 for _ in range(1000):
  rng.shuffle(pool)
  it=iter(pool);scores=cats([[next(it)for w in r]for r in rings])
  tests['pool'].append(scores)
  yes=[local.sample(r,len(r))for r in rings];same=cats(yes)
  assert same==obs
  tests['in_face'].append(same)
  shuffled=[r[:]for r in rings]
  for (i,_,_),pos in strata.items():
   for j,l in zip(pos,local.sample(pos,len(pos))):
    shuffled[i][j]=(rings[i][j][0],rings[i][l][1])
  ch=cats(shuffled)
  assert all(ch[k]==obs[k]for k in ['comparable','head','tail'])
  tests['fixed_margins'].append(ch)
 detail={}
 for tag,s in tests.items():
  detail[tag]={}
  for metric in ['one','both','pre_only','suf_only','comparable']:
   u=[x[metric]for x in s]
   detail[tag][metric]=dict(mean=mean(u),min=min(u),max=max(u),ge=sum(x>=obs[metric]for x in u),n=len(u))
 return dict(faces=len(rings),all=alllabels,valid=sum(x is not None for x in pool),observed=obs,tests=detail)
def components(row):
 # Union through the first occupant of each side/feature, not a clique search.
 lab=list(range(len(row)));where={}
 def root(j):
  while lab[j]!=j:j=lab[j]
  return j
 for j,w in enumerate(row):
  p=parts(w)
  if p:
   for vertex in enumerate(p):
    if vertex in where:lab[root(j)]=root(where[vertex])
    else:where[vertex]=j
 return [root(j)for j in range(len(row))]
def source(row):return [v or ('gap',j)for j,v in enumerate(row)]
def ari_emp(x,y):
 assert len(x)==len(y)
 a,b,c=pairs(x),pairs(y),pairs(list(zip(x,y)))
 den=len(x)*(len(x)-1)//2
 exp=a*b/den
 return (c-exp)/((a+b)/2-exp)if a+b!=2*exp else 0.
def own_ari(seq,gold):
 return sum(ari_emp(components(seq[s]),source(gold[s]))for s in seq)/len(seq)
def summary_ari(seq,gold,allg,variant):
 lab={s:components(v)for s,v in seq.items()};foreign=[]
 for s in seq:
  own=s if variant=='Astrolabium' else VIC[s]
  assert gold[s]==allg[own]
  foreign.extend(ari_emp(lab[s],source(v)) for k,v in allg.items()if k!=own)
 observed=own_ari(seq,gold)
 rng=Random(471 if variant=='Astrolabium' else 470)
 null=[]
 for j in range(3000):
  vals=[ari_emp(rng.sample(lab[s],len(seq[s])),source(gold[s]))for s in seq]
  null.append(sum(vals)/len(vals))
 return dict(mean=observed,foreign_mean=sum(foreign)/len(foreign),by={s:ari_emp(lab[s],source(gold[s])) for s in seq},
   components={s:len(set(lab[s]))for s in seq},null_mean=mean(null),n=len(null),tail=sum(x>=observed for x in null),
   plus1_p=(sum(x>=observed for x in null)+1)/(len(null)+1))
def count_stats(valid,hit,truth):
 return dict(both=hit,predicted=valid,true=truth,precision=None if not valid else hit/valid,
   recall=None if not truth else hit/truth)
def diagnostic(seq,gold):
 # Use the complete gold denominator, not just conveniently comparable pairs.
 n=valid=0;truth=Counter();pred=Counter();hits=Counter()
 for s,ws in seq.items():
  c=components(ws);ps=[parts(w)for w in ws];gs=gold[s]
  for i,j in combinations(range(len(ws)),2):
   a,b=gs[i],gs[j];u,v=ps[i],ps[j]
   if not a or not b:continue
   n+=1
   q=a==b;h=a[0]==b[0];t=a[1]==b[1]
   ok=bool(u and v)
   if ok:valid+=1
   hp=bool(ok and u[0]==v[0]);tp=bool(ok and u[1]==v[1])
   for k,p,y in [('head',hp,h),('tail',tp,t),('one',hp!=tp,q),('either',hp or tp,q),('class',c[i]==c[j],q),
                 ('head_to_pair',hp,q),('tail_to_pair',tp,q),('both',hp and tp,q)]:
    if y:truth[k]+=1
    if p:pred[k]+=1
    if p and y:hits[k]+=1
 return dict(n=n,comparable=valid,metrics={k:count_stats(pred[k],hits[k],truth[k])for k in ['one','either','head','tail','class','head_to_pair','tail_to_pair','both']},
             own=own_ari(seq,gold))
def main():
 f=folios();rng=Random(34);arms,idx,meta=grids();targets,all_lists,_=target_lists()
 q={'trim':pooled(f,rng,True),'raw':pooled(f,rng,False)}
 for k,v in q.items():print(k,v['valid'],v['observed'],v['tests']['pool']['one'],v['tests']['fixed_margins']['one'])
 res={}
 for k,d in targets.items():
  r=summary_ari(arms['first'],d,all_lists[k],k)
  print(k,r['mean'],r['foreign_mean'],r['plus1_p'])
  res[k]=dict(ari=r,diagnostics={tag:diagnostic(seq,d) for tag,seq in arms.items()})
 export(dict(pooled=q,ordered=res),'proxy.json')
if __name__=='__main__':main()

"""Independent output-side split enumeration plus direct full random keys."""
from exact import *
def alternative(units,targets):
 # Here split each candidate's own surface into nonempty slices, independent
 # of any prefix search over the pool. Identify which constraint rules it out.
 trial=Counter();accepted=[];level={}
 for goal in sorted(targets):
  status=0
  for cuts in itertools.combinations(range(1,len(goal)),len(units)-1):
   status=max(status,1)
   parts=[goal[a:b]for a,b in zip((0,)+cuts,cuts+(len(goal),))]
   if set(parts)-set(pool):continue
   status=max(status,2)
   m=dict(zip(units,parts))
   if [m[s]for s in units]!=parts:continue
   status=max(status,3)
   inds=[m[s]for s in set(units)if s in early]
   if len(inds)!=len(set(inds)):continue
   status=4
   accepted.append(tuple(sorted(m.items())))
  trial[['too_short','no_pool_partition','must_repeat','early_collision','reachable'][status]]+=1
  level[goal]=status
 assert sorted(accepted)==letters(units,targets,pool,early)
 return dict(trial),accepted,level
def check():
 results={}
 for k,groups in scenarios().items():
  states=[alternative(u,t)for u,t in zip(U,groups)]
  alts=[x[1]for x in states]
  for j in (1,2):
   allowed={x for x,z in states[j][2].items()if z==4}
   assert allowed==({expected[SLOTS[j][0]]}if k.endswith('all')else set())
  compatible=0
  for batch in itertools.product(*alts):
   d={k:v for line in batch for k,v in line}
   if any(d[s]!=v for row in batch for s,v in row):continue
   if len({d[s]for s in d if s in early})!=len(set(d)&early):continue
   assert all(can[s]==v for s,v in d.items())
   compatible+=1
  assert compatible==int(k.endswith('all'))
  results[k]=dict(constraint_failures={s[0]:a[0]for s,a in zip(SLOTS,states)},joint=compatible)
 return results
def mc(n=1_000_000):
 # Independent position extraction. Match both possible Python iteration orders
 # for the two special finals with the same one million base permutations.
 stages=scenarios();groups=stages['role.all'];allpool=stages['pooled.all'][0]
 N=len(pool);rng=random.Random(42)
 assert symbols[N:]==['y','m','n','g','h','l']
 index={s:i for i,s in enumerate(symbols)}
 a,b,c,d,e,f=[index[s]for s in ('d','o','a','r','ch','e')]
 keys=[('ay','l'),('l','ay')]
 summary={k:[Counter(),Counter(),[0]*4] for k in keys}
 for _ in range(n):
  arr=pool[:];rng.shuffle(arr)
  y,_,_,_,_,l=[rng.choice(pool)for j in range(6)]
  A,B=rng.choice(pool),rng.choice(pool)
  output0=arr[a]+arr[b]+arr[c]+arr[d]+y
  output3=arr[b]+l+y
  head1=arr[a]+arr[e]+arr[b]+l+arr[a]
  head2=arr[b]+arr[c]+l+arr[e]+arr[f]+arr[b]
  for order,X,Z in ((keys[0],A,B),(keys[1],B,A)):
   outputs=(output0,head1+X,head2+Z,output3)
   record=summary[order];count=relax=0
   for j,w in enumerate(outputs):
    if w in groups[j]:record[2][j]+=1;count+=1
    if w in allpool:relax+=1
   record[0][count]+=1;record[1][relax]+=1
 data={','.join(k):dict(full_permutation_trials=n,seed=42,by_hits={str(c):x for c,x in sorted(v[0].items())},pooled_by_hits={str(c):x for c,x in sorted(v[1].items())},slot_hits=v[2])for k,v in summary.items()}
 return data
if __name__=='__main__':
 evidence=check();print(evidence['role.all'],flush=True)
 trials=mc();print(trials)
 out('check.json',dict(exhaustive=evidence,random=trials))


"""Necessary order/marker constraints on word expansions; acceptance is NOT a recovered key."""
from pathlib import Path
from collections import defaultdict,Counter
import json,random
D=json.loads(Path('token_ids.json').read_text())
topics=json.loads(Path('topics.json').read_text())
orders={'A':list(range(1,36)),'M':[x['A'] for x in topics]}
def windows(L):
 for kind,ordr in orders.items():
  for start in range(len(ordr)-18):
   ch=ordr[start:start+19]
   if all(str(i) in L for i in ch):
    yield kind+str(start+1),ch,[L[str(i)] for i in ch]
def first_constraint(P,T,anchored=True):
 """A single repeated plaintext type must map to spans starting with the same output token.
 Each span has >=1 token, no upper bound, identity collisions allowed. 0 in T is a wildcard.
 If anchored=False, arbitrary prefix/suffix/gaps are allowed as well. Necessary not sufficient."""
 occ=defaultdict(list);ranks=defaultdict(list);lo=[];hi=[]
 for p,(x,y) in enumerate(zip(P,T,strict=True)):
  if len(y)<len(x):return dict(possible=False,reason='shorter',iteration=0,page=p)
  lo.append(list(range(len(x))))
  hi.append(list(range(len(y)-len(x),len(y))))
  if anchored:hi[-1][0]=0
  for q,w in enumerate(x):occ[w].append((p,q))
 v=[(w,d) for w,d in occ.items() if len(d)>1];v.sort(key=lambda t:-len(t[1]))
 # Frequency necessary condition by page. A one-page wildcard may meet different constraints
 # optimistically; not enforcing global consistency can only allow more matches.
 counts=[Counter(y) for y in T]
 def fail(tag,num,w,d):
  return dict(possible=False,reason=tag,iteration=num,word_id=w,occurrences=d)
 for w,d in v:
  req=Counter(p for p,q in d)
  a=None
  for p,k in req.items():
   c=counts[p]
   if c[0]>=k:continue
   z={j for j,t in c.items() if j and t+c[0]>=k}
   a=z if a is None else a&z
   if not a:return fail('multiplicity',0,w,d)
 for it in range(1,10001):
  changed=False
  for w,d in v:
   a=None
   for p,q in d:
    z=set(T[p][lo[p][q]:hi[p][q]+1])
    if 0 in z:continue
    a=z if a is None else a&z
    if not a:return fail('shared_start',it,w,d)
   if a is None:continue
   for p,q in d:
    L=lo[p][q];H=hi[p][q];Y=T[p]
    while L<=H and Y[L]!=0 and Y[L] not in a:L+=1
    while H>=L and Y[H]!=0 and Y[H] not in a:H-=1
    if L>H:return fail('start_domain',it,w,d)
    if L!=lo[p][q] or H!=hi[p][q]:changed=True
    lo[p][q],hi[p][q]=L,H
  for p,x in enumerate(P):
   L=lo[p];H=hi[p]
   for q in range(1,len(x)):
    if L[q]<=L[q-1]:L[q]=L[q-1]+1;changed=True
    if L[q]>H[q]:return fail('order',it,x[q],occ[x[q]])
   for q in range(len(x)-2,-1,-1):
    if H[q]>=H[q+1]:H[q]=H[q+1]-1;changed=True
    if L[q]>H[q]:return fail('order',it,x[q],occ[x[q]])
  if not changed:return dict(possible=True,iteration=it,reason='not_eliminated')
 raise RuntimeError("nonconvergence")
def synthetic(P,rng,marker_only=False):
 table={x:[rng.randrange(1,400) for _ in range(rng.randrange(1,7))] for x in sorted({w for row in P for w in row})}
 T=[]
 for row in P:
  s=[]
  for x in row:
   u=table[x]
   if marker_only:u=u[:1]+[rng.randrange(1,400) for _ in range(rng.randrange(6))]
   s+=u
  T.append([0 if rng.random()<.02 else x for x in s])
 return T
def test():
 data={'positive':0,'target':{}}
 rng=random.Random(7071543)
 for lbl,ch,P in windows(D['edition']['exact']):
  for flag in [False,True]:
   for anchored in [True,False]:
    T=synthetic(P,rng,flag)
    assert first_constraint(P,T,anchored)['possible']
    data['positive']+=1
 assert not first_constraint([[1,2],[1,3]],[[4,5,6],[5,7,6]],True)['possible']
 assert first_constraint([[1,2],[1,3]],[[4,5,6],[5,7,6]],False)['possible']
 assert not first_constraint([[1,1,1]],[[1,2,1,2]],True)['possible']
 assert first_constraint([[1,1,1]],[[1,2,0,1]],True)['possible']
 assert not first_constraint([[1,2,3],[1,2,3]],[[4,5,6],[4,6,5]],False)['possible']
 print('synthetic positives retained:',data['positive'],flush=True)
 for src in ['ZL','ZL_split','IT','VT','RF']:
  T=list(D[src]['exact'].values())
  results={}
  for case in ['exact','case']:
   for anchor in [True,False]:
    variant=case+('_anchored' if anchor else '_loose')
    out={}
    for lbl,ch,P in windows(D['edition'][case]):
      out[lbl]=dict(chapters=ch,**first_constraint(P,T,anchor))
    results[variant]=out
    print(src,variant,len(out),Counter(x['reason'] for x in out.values()),[k for k,x in out.items() if x['possible']][:4],flush=True)
  data['target'][src]=dict(n_rows=len(T),wildcards=sum(t.count(0) for t in T),results=results)
 return data
if __name__=='__main__':
 data=test()
 Path('expansion.json').write_text(json.dumps(data,separators=(',',':'))+'\n')


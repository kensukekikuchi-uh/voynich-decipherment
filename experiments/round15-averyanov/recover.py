"""Pair-by-pair decoding conditional on fixed public cells. A missing training word vetoes recovery."""
from grid import *
from proxy import diagnostic
from itertools import product
from random import Random
from statistics import median,mean
from math import comb
from copy import deepcopy
import gzip
T=table()
CELLS=defaultdict(set)
for a,b in product(ALPHA,repeat=2):
 for x,y in product(DECK,repeat=2):CELLS[T['prefix',x,a]+T['suffix',y,b]].add(a+b)
def cells(s):return CELLS.get(s,())
def listed(seq,gold,signs):
 return [(s,j,gold[s][j],w)for s in signs for j,w in enumerate(seq[s])if w is not None and gold[s][j] is not None]
def inverse(candidates,side,p):return {x for x in ALPHA if p in candidates[side][x]}
def train(rows):
 # Keep domains on the plaintext side. Hidden pi_r: plaintext -> code-table letter.
 missing=[(s,j+1,w)for s,j,b,w in rows if not cells(w)]
 base=dict(n=len(rows),empty=len(missing),first_missing=missing[:1],trigger=None)
 if missing:return None,{**base,'trigger':'training input not in public two-cell language'}
 if not rows:return None,{**base,'trigger':'no fixed training evidence'}
 D=[{a:set(ALPHA)for a in ALPHA}for _ in range(2)]
 while True:
  change=False
  for s,j,y,w in rows:
   cc=[v for v in cells(w)if all(v[i]in D[i][y[i]] for i in (0,1))]
   if not cc:return None,{**base,'trigger':('disjoint position',s,j+1,y,w)}
   for i in (0,1):
    y0=D[i][y[i]];p=y0&{v[i]for v in cc}
    if len(p)<len(y0):change=True;D[i][y[i]]=p
  for i in (0,1):
   # Propagate both directions using only forced permutations, no target positions.
   for a in ALPHA:
    V=D[i][a]
    if not V:return None,{**base,'trigger':('permutation exhaustion',i,a)}
    if len(V)==1:
     for b in ALPHA:
      if a!=b and D[i][b]&V:D[i][b]-=V;change=True
   for p in ALPHA:
    U=inverse(D,i,p)
    if not U:return None,{**base,'trigger':('inverse exhaustion',i,p)}
    if len(U)==1:
     u=next(iter(U))
     if len(D[i][u])>1:D[i][u]={p};change=True
  if not change:break
 return D,{**base,'forced':[sum(len(v)==1 for v in u.values())for u in D]}
literal=[{a:{a}for a in ALPHA}for _ in range(2)]
def predict(D,w):
 # No gold labels used in this function; conservative over-approximation of all possible decodings.
 if D is None:return (None,None)
 out=[]
 for i in (0,1):
  symbols={z[i]for z in cells(w)}
  answers={a for a in ALPHA if D[i][a]&symbols}
  out.append(next(iter(answers))if len(answers)==1 else None)
 return tuple(out)
FIELDS=['n','correct','wrong','unresolved','missing','left','right','only_one','unseen_n','unseen_correct','seen_n','seen_correct','both_unforced','is_ambiguous']
def score(D,rows,seen,details=False):
 d=dict.fromkeys(FIELDS,0);audit=[]
 for s,j,ans,w in rows:
  c=predict(D,w)
  if details:audit.append([s,j+1,w,''.join(a or '?'for a in c),ans])
  d['n']+=1
  d['is_ambiguous']+=int(len(cells(w))>1)
  side='seen'if ans in seen else 'unseen'
  d[side+'_n']+=1
  eq=[x==y for x,y in zip(c,ans)]
  d['left']+=int(eq[0]);d['right']+=int(eq[1]);d['only_one']+=int(sum(eq)==1)
  d['both_unforced']+=int(c==(None,None))
  if not cells(w):d['missing']+=1
  elif not all(c):d['unresolved']+=1
  elif not all(eq):d['wrong']+=1
  else:d['correct']+=1;d[side+'_correct']+=1
 assert d['n']==sum(d[k]for k in ['correct','wrong','unresolved','missing'])
 if details:d['traces']=audit
 return d
def actual():
 arms,index,meta=grids();answers=target_lists()[0];res={}
 for k,gold in answers.items():
  res[k]={}
  for tag,seq in arms.items():
   tr=listed(seq,gold,TRAIN);held=listed(seq,gold,TEST);last=listed(seq,gold,TEST[-2:])
   seen={u for s,j,u,w in tr}
   D,info=train(tr)
   result=dict(training=info,held_n=len(held),held_distinct=len(last),
     literal_train=score(literal,tr,set()),literal_held=score(literal,held,seen),
     literal_leaf_disjoint=score(literal,last,seen),
     masked_held=score(D,held,seen,True) if D is not None else None)
   if D is not None:result['masked_disjoint']=score(D,last,seen)
   res[k][tag]=result
  print(k,[(tag,r['training']['n'],r['training']['empty'],r['held_n'],r['literal_held']['missing'],r['literal_held']['correct'])for tag,r in res[k].items()])
 return dict(distinct_public=len(CELLS),ambig=Counter(map(len,CELLS.values())),trials=res)
def encode(gold,seed,marker):
 # Synthetic positive. Keep this key strictly inside generator.
 rng=Random(seed);keys=[dict(zip(ALPHA,rng.sample(ALPHA,len(ALPHA))))for i in (0,1)]
 def emit(i,a):
  role='prefix' if i==0 else 'suffix'
  arr=list(DECK)
  if i==0 and marker:arr=[t for t in arr if T[role,t,a].startswith('o')] or arr
  t=rng.choices(arr,[DECK[x]for x in arr])[0]
  return T[role,t,a]
 chunks={s:[tuple(emit(i,keys[i][c])for i,c in enumerate(b))if b else None for b in row]for s,row in gold.items()}
 return chunks
def join(c):return {s:[''.join(x)if x else None for x in a]for s,a in c.items()}
def generate(gold,seed,marker):
 # Keep training the same in all 3 conditions; shuffle only legal labels.
 full=encode(gold,seed,marker);r=Random(seed+2310000);cycle=deepcopy(full);suffix=deepcopy(full)
 for s in TEST:
  for block in [range(15),range(15,30)]:
   J=[j for j in block if gold[s][j]]
   k=r.randrange(1,len(J))
   for j,i,l in zip(J,J[k:]+J[:k],r.sample(J,len(J))):
    cycle[s][j]=full[s][i]
    suffix[s][j]=(full[s][j][0],full[s][l][1])
   for c in (cycle,suffix):
    for v in [0,1]:assert Counter(c[s][j][v]for j in J)==Counter(full[s][j][v]for j in J)
 return {'true':join(full),'cycle':join(cycle),'prefix':join(suffix)}
def simtrial(k,idx,mode,t,gold):
 seed=260000+1000*idx+100*mode+t
 source=generate(gold,seed,mode)
 tr=listed(source['true'],gold,TRAIN)
 seen={v for s,j,v,w in tr};D,info=train(tr)
 assert D is not None
 a=dict(seed=seed,list=k,prefer_o=mode,train_n=len(tr),train_forced=info['forced'])
 for cond,x in source.items():
  assert listed(x,gold,TRAIN)==tr
  s=score(D,listed(x,gold,TEST),seen)
  d=score(D,listed(x,gold,TEST[-2:]),seen)
  if cond=='true':assert s['wrong']==0 and s['missing']==0
  diag=diagnostic({k:x[k]for k in TEST},gold)
  a[cond]=dict(test=s,leaf=d,profile=diag)
 return a
def compare(vals,other):
 diffs=[x-y for x,y in zip(vals,other)]
 w=sum(d>0 for d in diffs);l=sum(d<0 for d in diffs)
 return dict(wins=w,losses=l,ties=len(vals)-w-l,p=sum(comb(w+l,i)for i in range(w,w+l+1))/(2**(w+l)),median_delta=median(diffs))
def finite(z):
 s=sorted(x for x in z if x is not None)
 if not s:return None
 return dict(n=len(s),median=median(s),minimum=min(s),maximum=max(s),mean=mean(s))
def summarise(rows):
 out={}
 for cond in ['true','cycle','prefix']:
  seq=[r[cond]for r in rows]
  out[cond]={part:{name:finite(s[part][name]for s in seq)for name in FIELDS}for part in ['test','leaf']}
  out[cond]['ari']=finite(q['profile']['own']for q in seq)
  out[cond]['proxy']={k:{t:finite(r['profile']['metrics'][k][t]for r in seq)for t in ['precision','recall']}for k in seq[0]['profile']['metrics']}
 for part in ['test','leaf']:
  y=[r['true'][part]['correct']for r in rows]
  n=rows[0]['true'][part]['n'];assert all(r['true'][part]['n']==n for r in rows)
  cmp={c:compare(y,[r[c][part]['correct']for r in rows])for c in ['cycle','prefix']}
  out[part+'_comparison']=dict(median_rate=median(y)/n,comparisons=cmp,adequate=median(y)/n>=.60 and all(d['p']<=.01 for d in cmp.values()))
 out['ari_vs_correct_order']={c:compare([r['true']['profile']['own']for r in rows],[r[c]['profile']['own']for r in rows])for c in ['cycle','prefix']}
 return out
def controls():
 out={};alltrials=[]
 for idx,(k,gold) in enumerate(target_lists()[0].items()):
  out[k]={}
  for mode in (0,1):
   rows=[simtrial(k,idx,mode,t,gold)for t in range(64)]
   alltrials+=rows;u=summarise(rows);out[k][str(mode)]=u
   print(k,mode,[u[s]['test']['correct']['median']for s in ['true','cycle','prefix']],u['test_comparison']['adequate'],u['leaf_comparison']['adequate'])
 content=('\n'.join(json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':'))for x in alltrials)+'\n').encode()
 Path('counterfactuals.jsonl.gz').write_bytes(gzip.compress(content,compresslevel=9,mtime=0))
 return out
if __name__=='__main__':
 export(controls(),'power.json')
 export(actual(),'recovery.json')

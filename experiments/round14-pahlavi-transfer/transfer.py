"""Two different questions: the author's shape notation, and its putative pronunciation."""
import itertools,hashlib,sys,re,os,json,math
from pathlib import Path
from collections import Counter,defaultdict
from functools import cache
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
A=H.parent/'round13-pahlavi'
J=lambda x:json.loads(x.read_text())
for line in (H/'locked.txt').read_text().splitlines():
 d,p=line.split();assert hashlib.sha256((H/p).read_bytes()).hexdigest()==d
LEG=J(A/'legend.json');PLAN=J(H/'plan.json');EX=J(H/'examples.json')
V,P,U=[PLAN[k]for k in ['V','P','first']]
N=len(P);PERMS=list(itertools.permutations(range(N)));identity=PERMS[0]
def read(ed):
 r=J(A/'transcriptions.json')[ed];f=r['source']
 fn=next(d/f for d in [D,H.parent,H.parent/'structure',A/'inputs'] if (d/f).is_file())
 assert hashlib.sha256(fn.read_bytes()).hexdigest()==r['sha256']
 data=defaultdict(list)
 for li in fn.read_text('latin1').splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)\.([^,]+),[^>]+>\s*(.*)$',li)
  if not m:continue
  leaf,n,s=m.groups()
  s=re.sub('<[^>]*>','',s.replace('<->','.')).replace('{','').replace('}','')
  s=re.sub(r'@[0-9]+;','?',s)
  for nword,w in enumerate(s.split('.'),1):
   if w:data[leaf].append((n,nword,w.replace(',','')))
 return data
def choices(x):
 m=re.search(r'\[([^][]+)\]',x)
 if not m:return [x]
 return [q for r in m[1].split(':')for q in choices(x[:m.start()]+r+x[m.end():])]
def make():
 rules={'table':{k:[v[0]] for k,v in LEG.items()}}
 b={k:set(z) for k,z in rules['table'].items()}
 for k,v in PLAN['add'].items():b.setdefault(k,set()).update(v)
 rules['examples']={k:sorted(z) for k,z in b.items()}
 # Direct author V to P. No reverse-image guesses required.
 g={v[0]:v[1].split() for k,v in LEG.items()}
 g.update(PLAN['sound_extra'])
 rules['v']=g
 return rules
R=make()
def norm(s,mode):
 z=s.translate(str.maketrans('āēīōūv','aeiouw'))
 if mode!='vFull':z=re.sub('[aeiou]','',z)
 if mode=='vMerge':z=z.translate(str.maketrans('tpkl','dbgr'))
 return z
@cache
def arcs(x,mode):
 sound=mode.startswith('v')
 rule=R['v' if sound else mode]
 rows=[]
 for i,c in enumerate(x):
  a=[]
  for k,v in rule.items():
   if x.startswith(k,i):
    out=set(norm(t,mode) for t in v) if sound else set(v)
    if sound and ((k=='y' and i==len(x)-1) or (k=='o' and i in (0,len(x)-1)) or (k=='h' and mode!='vFull')):out.add('')
    a.append((i+len(k),tuple(sorted(out))))
  rows.append(a or [(i+1,('!',))])
 return rows
def step(cur,out,t):
 for c in out:
  v=[cur[0]+1]
  for j,y in enumerate(t):v.append(min(cur[j+1]+1,v[j]+1,cur[j]+(c!=y)))
  cur=v
 return cur
@cache
def dist(x,t,mode):
 if mode.startswith('v'):t=norm(t,mode)
 if mode=='direct':return min(step(list(range(len(t)+1)),f,t)[-1]for f in choices(x))
 best=10**8
 for z in choices(x):
  cost=[list(range(len(t)+1))]+[[10**6]*(len(t)+1)for _ in z]
  for i,row in enumerate(arcs(z,mode)):
   for j,a in row:
    for v in a:
     nxt=step(cost[i],v,t);cost[j]=list(map(min,cost[j],nxt))
  best=min(best,cost[-1][-1])
 return best
def matrix(src,mode,targets=None):
 if targets is None:targets=U if mode=='direct' else P if mode.startswith('v') else V
 return [[dist(w,z,mode) for z in targets]for w in src]
def assignments(m):
 assert len(m)==N
 costs=[sum(m[j][p[j]] for j in range(N))for p in PERMS]
 diag=[m[j][j]for j in range(N)]
 nearest=[[j for j,val in enumerate(v)if val==min(v)]for v in m]
 return dict(matrix=m,diagonal=diag,nearest_1based=[[k+1 for k in l]for l in nearest],score=sum(diag),permutations_tying_or_better=sum(c<=sum(diag)for c in costs),n=len(costs),hist=dict(sorted(Counter(costs).items())),exact=sum(x==0 for x in diag),exact_unique=sum(v==[j] and diag[j]==0 for j,v in enumerate(nearest)))
def windows(rows):
 return [rows[i:i+N]for i in range(len(rows)-N+1)]
def unordered(m):
 # distinct source rows per name, no sequence assumption
 d={0:(0,[])}
 for i,v in enumerate(m):
  for mask,(cost,z) in list(d.items()):
   for j,val in enumerate(v):
    if mask>>j&1:continue
    ms=mask|1<<j
    if ms not in d or d[ms][0]>val+cost:d[ms]=(cost+val,z+[(i,j,val)])
 return d[(1<<N)-1]
def survey(data,mode,globaltest=False):
 rows=data['f77v'];M=matrix([w for _,_,w in rows],mode)
 v,sol=unordered(M)
 hits=[sum(l[j]==0 for l in M)for j in range(N)]
 allcosts=[sum(M[x+j][j]for j in range(N))for x in range(len(rows)-N+1)]
 actual=min(allcosts);starts=[i for i,c in enumerate(allcosts)if c==actual]
 # all orderings of the same 7 names can optimize their starting point
 import numpy as np
 a=np.array(M,dtype='int32')
 best=np.full(len(PERMS),1<<20,dtype='int32')
 p=np.array(PERMS,dtype='int32').T
 for i in range(0,len(PERMS),320):
  val=sum(a[j:j+len(rows)-N+1,p[j,i:i+320]] for j in range(N))
  best[i:i+320]=np.min(val,axis=0)
 assert best[0]==actual
 out=dict(present=hits,unordered_score=v,unordered_path=[[j+1,i+1,rows[i],k]for i,j,k in sorted(sol,key=lambda z:z[1])],
          window_score=actual,window_count=len(starts),window_examples=[rows[i:i+N] for i in starts[:2]],
          orders_tying_or_better=int((best<=actual).sum()),n=len(PERMS),order_hist=dict(sorted(Counter(map(int,best)).items())))
 if globaltest:
  foreign={}
  for leaf,ls in data.items():
   if leaf=='f77v' or len(ls)<N:continue
   a=matrix([w for _,_,w in ls],mode)
   value=min(sum(a[x+j][j]for j in range(N)) for x in range(len(ls)-N+1))
   foreign[leaf]=value
  out.update(other_leaves=len(foreign),other_best=min(foreign.values()),other_best_loci=[q for q,k in foreign.items()if k==min(foreign.values())],others_as_good=[q for q,k in foreign.items()if k<=actual],other_hist=dict(sorted(Counter(foreign.values()).items())))
 return out
def compute():
 ex={mode:[dist(re.sub(r'[.,]','',x),t,mode)for x,t in EX]for mode in ['table','examples']}
 res={'calibration_cost':ex,'sound_from_printed_V':{mode:assignments(matrix(V,mode))for mode in ['vFull','vBare','vMerge']},'editions':{}}
 for ed in ['ZL','IT','VT','RF']:
  data=read(ed);top=[x for x in data['f77v'] if x[0] in '12345' and x[0].isdigit() and int(x[0])<=5]
  assert len(top)==7,(ed,top)
  # Exploratory: the physically top row then bottom, left to right, unlike ZL's records
  geom=[top[i] for i in [0,1,4,6,2,3,5]]
  res['editions'][ed]=obj=dict(top_actual=top,after_viewing_row_order=geom)
  for mode in ['direct','table','examples']:
   obj[mode]=survey(data,mode,globaltest=(ed=='ZL'))
   obj[mode]['after_viewing']=assignments(matrix([z[2]for z in geom],mode))
   print(ed,mode,'pre',obj[mode]['window_score'],obj[mode]['orders_tying_or_better'],'unordered',obj[mode]['unordered_score'],'image',obj[mode]['after_viewing']['diagonal'],flush=True)
 for k,q in res['sound_from_printed_V'].items():print(k,q['diagonal'],q['exact_unique'],q['permutations_tying_or_better'])
 return res
if __name__=='__main__':
 (H/'result.json').write_text(json.dumps(compute(),indent=1,ensure_ascii=False)+'\n')


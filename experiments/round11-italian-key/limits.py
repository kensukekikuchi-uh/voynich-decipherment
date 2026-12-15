"""What does sparse support allow? Exact tails at best possible co-presence conditional on observed margins. Reporting only."""
from pathlib import Path
import math,json,hashlib
import numpy as np
from scipy.stats import hypergeom
from collections import Counter,defaultdict
H=Path(__file__).resolve().parent
def limits(rows,x='F',y='f'):
 d=defaultdict(list)
 table=Counter()
 for r in rows:
  if not r['n']:continue
  a=int(bool(r[x]));b=r[y]
  table[a,b]+=1
  if b!='?':d[r['language'],r['tercile']].append((a,int(b=='Y')))
 best=1;minbest=[];maxobs=0;obs=0
 for k,z in d.items():
  n=len(z);u=sum(i for i,j in z);v=sum(j for i,j in z);p=float(hypergeom.pmf(min(u,v),n,u,v))
  best*=p;minbest.append([list(k),n,u,v,p]);maxobs+=min(u,v);obs+=sum(i*j for i,j in z)
 a,b,c=[table[1,key] for key in ('Y','N','?')]
 e,f,g=[table[0,key] for key in ('Y','N','?')]
 bounds=[a/(a+b+c)-(e+g)/(e+f+g),(a+c)/(a+b+c)-e/(e+f+g)] if min(a+b+c,e+f+g)>0 else None
 return dict(attainable_min_p=best,observed_joint=obs,max_joint=maxobs,blocks=minbest,table=[a,b,c,e,f,g],bounds=bounds)
if __name__=='__main__':
 r=json.loads((H/'tests.json').read_text())['sources']['ZL']['rows']
 out={}
 for key in ['all','early','late']:
  z=[a for a in r if key=='all' or a['half']==key]
  out[key]={x+y:limits(z,x,y) for x,y in [('F','f'),('F','f2'),('L','l'),('L','l2')]}
  print(key,{j:[k['attainable_min_p'],k['table'],k['bounds']] for j,k in out[key].items()})
 target=H/'limits.json';target.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
 print(hashlib.sha256(target.read_bytes()).hexdigest())


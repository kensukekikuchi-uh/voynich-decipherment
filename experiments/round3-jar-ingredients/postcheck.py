from analyse import read,simulate,B
from math import comb
import json

def cdf(sizes,p,limit):
 d=[1.]+[0.]*limit
 for m in sizes:
  d=[v*(1-p)+(d[i-m]*p if i>=m else 0.) for i,v in enumerate(d)]
 return sum(d)
def cut(sizes,limit):
 lo,hi=0.,1.
 for _ in range(64):
  mid=(lo+hi)/2
  if cdf(sizes,mid,limit)>.05:lo=mid
  else:hi=mid
 return round((lo+hi)/2,8)
def runpost():
 d=read('results.json');raw=read('panel_data.json');rates={'one_tenth':.1,'one_fifth':.2}
 for src in ('all','only5','explicit','explicit_noexp'):
  obs=d['reference'][src];e=sum(int(z)*k for z,k in obs['histogram'].items())/obs['total']
  pi=(obs['y']-e)/(obs['n']-e);assert 0<pi<1
  rates[src]=pi;rates[src+'_halved']=pi/2
 out={}
 for s in ['ZL','RF']:
  g=d['manuscript'][s]['main']
  n=g['n'];y=g['y'];panels=[z[0]for z in g['areas'].values()];assert sum(panels)==n
  assert d['simulation'][s]['all']['eligible']==n
  v={'n':n,'y':y,'panels':panels,'row_threshold':cut([1]*n,y),'panel_threshold':cut(panels,y),'runs':{}}
  for label,p in rates.items():
   r=simulate(raw[s],p,4000,seed=739251)
   a=cdf([1]*n,p,y);b=cdf(panels,p,y)
   assert abs(a-sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(y+1)))<1e-11
   v['runs'][label]={k:r[k]for k in ['probability','K','seed','success','rate','avg_injections','avg_hits']}
   v['runs'][label].update(row_tail=round(a,8),panel_tail=round(b,8))
  out[s]=v
 return out
if __name__=='__main__':
 out=runpost();(B/'postcheck.json').write_text(json.dumps(out,indent=1)+'\n')
 for s,v in out.items():
  print(s,v['row_threshold'],v['panel_threshold'])
  for k,w in v['runs'].items():print(k,' '.join(str(w[z])for z in ['probability','success','rate','row_tail','panel_tail']))

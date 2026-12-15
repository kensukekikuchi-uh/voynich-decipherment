"""Order tests, pooling only broad-layout exchanges for conditional null."""
import json,re,random
from pathlib import Path
from itertools import combinations
import numpy as np
from scipy.optimize import linear_sum_assignment
R=39999
def rows(g):
 r=json.loads(Path('sources_'+('AP' if g=='A' else g)+'.json').read_text())
 r.sort(key=lambda x:(int(re.findall(r'\d+',x['file'])[0]),x['file'][-5]))
 random.Random('balnea:morphology:trial01:'+g).shuffle(r)
 cod={t[0]:(frozenset(t[1].replace('-','')),frozenset(t[2].replace('-',''))) for t in [l.split() for l in Path(f'codes_{g}.txt').read_text().splitlines() if l.strip()]}
 assert len(cod)==len(r)
 rr={}
 for i,k in enumerate(r):
  code=g+str(i+1).zfill(2)
  pair=cod[code]
  assert pair[0]<=set('GZ') and pair[1]<=set('adtecvbhsfxjuoglpkrni')
  n=int(re.findall(r'\d+',k['file'])[0])
  pos={'M':n-1,'A':n,'V':(n-75)*2+('v.' in k['file'])+1}[g]
  rr[pos]=(code,k['file'],*pair)
 assert len(rr)==len(cod)
 return rr
def field(d):return json.dumps(d,ensure_ascii=False,indent=2,default=lambda y:''.join(sorted(y)))+'\n'
def common(a,b):return len(a[3]&b[3])
def jac(a,b):
 return common(a,b)/max(1,len(a[3]|b[3]))
def rough(a,b):return 1-len(a[2]^b[2])/2
def perm(B,seed,condition):
 rng=np.random.default_rng(seed)
 p=np.tile(np.arange(len(B)), (R,1))
 classes={}
 for i,b in enumerate(B):classes.setdefault(b[2] if condition else '',[]).append(i)
 for j in classes.values():
  if len(j)>1:p[:,j]=rng.permuted(p[:,j],axis=1)
 return p,{''.join(sorted(k)):len(v) for k,v in classes.items()}
def estimate(b,s):
 return dict(monte_carlo_mean=round(float(np.mean(b)),6),q95=round(float(np.quantile(b,.95)),6),at_least=int((b>=s-1e-10).sum()),p=round((1+int((b>=s-1e-10).sum()))/(R+1),7))
def test(A,B,seed,scan,blank=False):
 sim=np.array([[jac(a,b) for b in B] for a in A])
 layout=np.array([[rough(a,b) for b in B] for a in A])
 ix=np.arange(len(A))
 if blank:
  assert not A[2][3] and A[2][1]=='V76r.jpg'
  ix=ix[ix!=2]
 y,x=linear_sum_assignment(-sim[ix])
 n=len(B)-len(A)+1 if scan else 1
 def scores(s,p=None):
  if p is None: return np.array([s[ix,ix+i].mean() for i in range(n)])
  z=np.zeros(len(p))
  for i in range(n):z=np.maximum(z,s[ix,p[:,ix+i]].mean(axis=1))
  return z
 actual=scores(sim)
 best=int(actual.argmax())
 layout_scores=scores(layout)
 aligned=[(A[x],B[x+best]) for x in ix]
 floor=sum(jac(a,b)>=.5 and common(a,b)>=2 for a,b in aligned)
 blank_cond={}
 for conditioned in [False,True]:
  p,blocks=perm(B,seed+int(conditioned),conditioned)
  blank_cond['same_GZ' if conditioned else 'free']=dict(blocks=blocks,details=estimate(scores(sim,p),actual.max()),coarse=estimate(scores(layout,p),layout_scores.max()))
 out=dict(scores=actual.round(6).tolist(),best_offset=best,maximum=round(float(actual.max()),6),coarse_scores=layout_scores.round(6).tolist(),
   coarse_maximum=round(float(layout_scores.max()),6),qualifying_pairs=int(floor),null=blank_cond,unrestricted_hungarian_maximum=round(float(sim[ix[y],x].mean()),6),
   even_with_no_order_qualifying_pairs=int(sum(jac(A[i],b)>=.5 and common(A[i],b)>=2 for i in ix for b in B)),
   eligible=bool(floor>=3 and all(r['details']['p']<=.05/4 for r in blank_cond.values())),
   best_pairs=[dict(first=a[1],second=b[1],intersect=''.join(sorted(a[3]&b[3])),union=''.join(sorted(a[3]|b[3])),J=round(jac(a,b),5)) for a,b in aligned])
 return out
def summarise(rr):
 from collections import Counter
 return dict(n=len(rr),G=sum('G' in b[2] for b in rr.values()),Z=sum('Z' in b[2] for b in rr.values()),detail=dict(sorted(Counter(c for b in rr.values() for c in b[3]).items())))
if __name__=='__main__':
 groups={g:rows(g) for g in 'VMA'}
 v,m,a=groups.values()
 assert len(v)==20 and len(m)==30 and len(a)==35
 V=[v[i] for i in range(1,21)]
 M=[m[i] for i in range(1,31)]
 A=[a[i] for i in range(1,36)]
 peers=json.loads(Path('topics.json').read_text())
 assert all(r['M']==i+1 for i,r in enumerate(peers))
 control=[a[t['A']] for t in peers]
 known=[t for t in peers if not t['uncertain']]
 data={'replicates':R,'counts':{g:summarise(r) for g,r in groups.items()}}
 data['controls']={'topic':test(M,control,9130,False),'secure':test([m[t['M']] for t in known],[a[t['A']] for t in known],9400,False),
 'topic_order':test(M,A,9360,True),'first19':test(M[:19],A,9390,True)}
 data['target']={}
 for n,(g,P) in enumerate([('M',M),('A',A)]):
  data['target'][g]=test(V[:2]+V[3:],P,11095+n*100,True)
  data['target'][g+'20']=test(V,P,12148+n*100,True,True)
 Path('order.json').write_text(field(data))
 Path('observations.json').write_text(field({g:dict(sorted(r.items())) for g,r in groups.items()}))
 print(data['counts'])
 for k in ['controls','target']:
  for g,rec in data[k].items():
   print(k,g,rec['maximum'],rec['best_offset'],rec['qualifying_pairs'],rec['even_with_no_order_qualifying_pairs'],rec['unrestricted_hungarian_maximum'],[rec['null'][h]['details']['p'] for h in ['free','same_GZ']],rec['eligible'])

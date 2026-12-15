"""Orientation calibration; no raw labels saved."""
import json,pathlib,hashlib
from rules import *
from controls import run as check
N=4999
def codes(base):
 return {code:dict(n=len(t),multiples=sum(len(w)>1 for w in t),uncertain=sum('?' in ''.join(w) for w in t),lengths=[len(''.join(w)) for w in t]) for code,t in base.items()}
def rotations(vs,d):
 X=d[:,A]
 high=np.zeros(len(X),float)
 run3=np.zeros(len(X),bool)
 out={model:np.zeros(len(X),float) for model in defining}
 for v in vs:
  t,u=v.batch(X)
  high=np.maximum(high,t)
  run3|=u
  out[v.mode]=np.maximum(out[v.mode],t)
 return dict(any_model=high,any_sa3=run3.astype(float),**out)
def generate(method):
 rng=np.random.default_rng(8243642 if method=='unrestricted' else 8243643)
 for k in range(N):
  if method=='unrestricted':x=rng.permutation(28)
  else:
   y=(np.arange(28)+rng.integers(2))%28
   x=y.reshape(14,2)[rng.permutation(14)].flatten()
  yield x
def null(vs,obs,method):
 d=np.array(list(generate(method)),np.int32)
 assert np.all(np.sort(d,axis=1)==np.arange(28))
 z=Counter()
 by={k:[] for k in obs}
 # Shuffles shared across models and transcriptions. Scan orientations afresh.
 for l in range(0,N,320):
  t=rotations(vs,d[l:l+320])
  for key,actual in obs.items():
   z[key]+=int(np.count_nonzero(t[key]>=actual-1e-11))
   by[key].append(t[key])
 r={key:dict(null_ge=z[key],B=N,upper=(z[key]+1)/(N+1),
          mean=round(float(np.concatenate(by[key]).mean()),8),
          quantiles_50_95_99=[round(float(t),8) for t in np.quantile(np.concatenate(by[key]),[.5,.95,.99])])
         for key in obs}
 print(method, 'omnibus',r['any_model'],'any3',r['any_sa3'],flush=True)
 return r
def main():
 check()
 base=read();s=codes(base);print(s,flush=True)
 vs=list(variants(base))
 obs=rotations(vs,np.arange(28)[None,:]);obs={k:float(v[0]) for k,v in obs.items()}
 rows=[v.batch(A[None,...],True) for v in vs]
 for name in defining:
  best=max([r for r in rows if r['model']==name],key=lambda q:q['T'])
  print({k:best[k] for k in ['variant','train','train_max','tied','hold_sum','hold_den','T','exact']},flush=True)
  assert abs(best['T']-obs[name])<1e-8
 print('Exact hits',sum(len(a['exact']) for a in rows),'3 run',sum(len(a.get('pure3',[])) for a in rows),'4 run',sum(len(a.get('pure4',[])) for a in rows),'metagram',sum(len(a.get('metagram_only',[])) for a in rows),flush=True)
 z={m:null(vs,obs,m) for m in ['unrestricted','pair']}
 s=json.dumps(dict(input=s,number_of_views=len(vs),orientation_count=len(A),observed=obs,null=z,diagnostics=rows),indent=1)+'\n'
 p=pathlib.Path('results.json')
 if p.exists():assert p.read_text()==s
 else:p.write_text(s)
if __name__=='__main__':main()

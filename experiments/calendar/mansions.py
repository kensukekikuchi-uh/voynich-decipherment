"""Cross-reference f69v's 28 ray labels with 360/28 equal-sector assignments."""
from degree import *
from rings import matrix
def design():
 P=panels(read('ZL'))
 keys,perms,params=orderings(P)
 spoke=[f'f69v.{n}' for n in range(4,32)]
 sectors=(((np.array(numbers).repeat(30)*30+perms)*2+1)*28)//720
 assert set(sectors[0][180:])==set(range(14,21))
 assert set(sectors[0][:180]).isdisjoint(range(14,21))
 index=np.concatenate([(d*sectors+i)%28 for d in (1,-1) for i in range(28)])
 choices=[[d,i]+par for d in (1,-1) for i in range(28) for par in params]
 return keys,spoke,index,choices
def val(sim,Y):
 # For each test label, its assigned f69v label stays inside a fixed unseen quarter.
 assert set(Y[:180]).isdisjoint(Y[180:])
 unseen=np.unique(Y[180:])
 assert len(unseen)==7
 A=sim[180:]; y=Y[180:]; x=np.arange(90)
 score=float(A[x,y].sum())
 acc=np.array([A[y==t].sum(axis=0) for t in unseen])
 sh=np.array(list(itertools.permutations(unseen.tolist())))
 n1=acc[np.arange(7),sh].sum(axis=1)
 shifts=(np.arange(30)[:,None]+np.arange(30)[None,:])%30
 n2=0
 for j in range(3):
  rows=np.arange(j*30,30+j*30)
  vals=A[rows[None,:],y[rows[shifts]]].sum(axis=1)
  n2=n2+vals.reshape([30 if k==j else 1 for k in range(3)])
 def stats(a):return dict(n=a.size,obs=score,mean=float(a.mean()),p=float((a>=score-1e-10).mean()),max=float(a.max()),sd=float(a.std()))
 return dict(reallocate_7=stats(n1),rotate_30=stats(n2))
def run():
 keys,spoke,As,pars=design()
 out={'ordered_spokes':spoke,'num_search_settings':len(As),'params':['spoke_dir','spoke_offset','reverse_aries','reverse_taurus','reverse_bands','degree_dir','degree_offset'],'tests':{}}
 ds={k:read(k) for k in PATH}
 for metric in ['eq','ngram']:
  A={v:matrix([d[k]['join'] for k in keys],[d[k]['join'] for k in spoke],metric) for v,d in ds.items()}
  def select(Z):
   sc=Z[np.arange(180),As[:,:180]].sum(axis=1).round(10)
   best=int(np.argmax(sc)); Y=As[best]
   return best,Y,dict(best=best,alignment=pars[best],training_total=float(sc[best]),ties=int((sc==sc[best]).sum()))
  b,y,r=select(A['ZL'])
  r['validation']={v:val(z,y) for v,z in A.items()}
  r['held_spokes']=[spoke[t] for t in y[180:]]
  r['observed_matches']=[[keys[j],spoke[t]] for j,t in enumerate(y) if A['ZL'][j,t]==1]
  out['tests'][metric]=r
  print(metric,pars[b],r['training_total'],r['ties'],r['validation']['ZL'])
  for v,check in r['validation'].items():print(v,tuple(round(mm['p'],4) for mm in check.values()))
 # Synthetic positive: insert each ray's exact literal quoted label into one in four locations.
 rng=np.random.default_rng(20261215)
 wx=[ds['ZL'][k]['join'] for k in spoke];v0=[ds['ZL'][k]['join'] for k in keys]
 selected=rng.random(len(v0))<.25
 x=[wx[t] if z else w for z,t,w in zip(selected,As[0],v0)]
 Z=matrix(x,wx,'ngram')
 b,y,r=select(Z)
 r['validation']=val(Z,y)
 r['agreement_all']=int(sum(y==As[0]));r['n_affected']=int(sum(selected));r['n_test_affected']=int(sum(selected[180:]))
 print('plant',r); out['planted']=r
 (BASE/'mansions.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run()

"""Earlier external comparator: the first Lapidario. See PROTOCOL.md."""
from degree import *
from rings import clock
REF=json.loads((BASE/'lapidary_data.json').read_text())
included=list(REF)
test=included[-3:]
align=[numbers.index(signs.index(s)) for s in included]
mask=np.isin(np.arange(270)//30,align)
pan=panels(read('ZL'))
KEYS,PERM,PARAM=orderings(pan)
KYS=np.array(KEYS)[mask].tolist()
PERM=PERM[:,mask]
ANGLES=clock()
def fixed():
 d={}
 for s in included:
  layout=[]
  for f in folio:
   if signs[folio[f]]!=s:continue
   for band in pan[f]:
    path=list(reversed(band)) if len(band)==4 else sorted(band,key=lambda k:(.75-ANGLES[k])%1)
    layout.extend(path)
  assert len(layout)==30
  d.update({k:i for i,k in enumerate(layout)})
 return np.array([d[k] for k in KYS])
FIX=fixed()
BANDS=[[len(a) for a in pan[f]] for f in ['f72v1','f73r','f73v']]
def std(arr):
 a=np.array(arr,float).reshape(7,30)
 return np.nan_to_num((a-np.nanmean(a,1,keepdims=True))/np.nanstd(a,1,keepdims=True))
def targets(field):
 if field=='first_figure':return np.array([REF[s][field].split() for s in included])
 y=[[int(x) if x not in [None,'?'] else None for x in REF[s][field]] for s in included]
 return std(y)
def representations(words):
 H=kgram(words)
 hl=H[np.ix_(mask,mask)]
 # Keep diagonals out of group comparisons. Within-sign raw grams, not globally residualized.
 def vectors(ws):
  pairs=[(i,j) for i in range(30) for j in range(i)]
  gs=[{w[i:i+n] for n in (1,2,3) for i in range(len(w)-n+1)} for w in ('^'+word+'$' for word in ws)]
  vals=np.array([len(gs[i]&gs[j])/math.sqrt(len(gs[i])*len(gs[j])) for i,j in pairs])
  return (vals-vals.mean())/vals.std()
 hv=[vectors(ws) for ws in np.array(words)[mask].reshape(7,30)]
 lens=std([len(re.sub(r'ckh|cth|cfh|cph|ch|sh','X',w)) for w in np.array(words)[mask]])
 return hl,hv,lens
def sim(arr,v):
 i,j=np.tril_indices(30,-1); H=(arr[:,i]==arr[:,j]).astype(float)
 return (H@v)/len(v)/H.std(axis=1)  # v is centered
def candidate_scores(data,field,Y):
 K,V,L=data
 A=Y[np.arange(210)//30,PERM].reshape(len(PERM),7,30)[:,:4,:]
 if field=='first_figure':return sum(sim(A[:,i],V[i]) for i in range(4))/4
 if field=='name_lengths':return np.mean(A*L[:4],axis=(1,2))
 W=K[:120,:120].copy()
 for i in range(4):W[30*i:30*i+30,30*i:30*i+30]=0
 a=A.reshape(len(A),120)
 return np.sum((a@W)*a,axis=1)/(120*90)
def group_rotations(groups):
 begin=0; ways=[]
 for n in groups:
  ways.append([np.roll(np.arange(begin,begin+n),t) for t in range(n)])
  begin+=n
 assert begin==30
 return np.array([np.concatenate(z) for z in itertools.product(*ways)])
def exact(groups):
 obs=float(sum(z[0] for z in groups))
 A,B,C=groups
 ab=(A[:,None]+B[None,:]).ravel()
 hits=len(C)-np.searchsorted(np.sort(C),obs-ab-1e-10,side='left')
 N=int(np.prod([len(x) for x in groups]))
 return dict(p=float(hits.sum()/N),N=N,at_least=int(hits.sum()),mean=float(sum(x.mean() for x in groups)/3),
  sd=float(math.sqrt(sum(x.var() for x in groups))/3))
perms=[group_rotations([30])]*3
ringperms=[group_rotations(x) for x in BANDS]
def evaluate(data,field,y):
 K,V,L=data
 if field!='first_figure':
  scores=L[4:] if field=='name_lengths' else (K[120:,:120]@y[:4].ravel()).reshape(3,30)/120
 def given(j,P):
  a=y[j+4][P]
  if field=='first_figure':return sim(a,V[j+4])
  return (a@scores[j])/30
 whole=[given(j,p) for j,p in enumerate(perms)]
 rings=[given(j,p) for j,p in enumerate(ringperms)]
 obs=[float(x[0]) for x in whole]
 assert np.allclose(obs,[x[0] for x in rings])
 z=dict(observed=float(np.mean(obs)),per_sign=obs,exact_sign_rotation=exact(whole),physical_ring_rotation=exact(rings))
 z['bonferroni_max_p']=min(1.,10*max(z['exact_sign_rotation']['p'],z['physical_ring_rotation']['p']))
 if field not in ('first_figure','name_lengths'):
  truth=y[4:];ok=truth!=0;hits=(scores>0)==(truth>0)
  z.update(correct=int(hits[ok].sum()),n=int(ok.sum()),prediction_scores=scores.tolist(),target_sign=np.sign(truth).astype(int).tolist(),
           null_expected_hits=float(sum(np.mean([((scores[j]>0)==(truth[j,p]>0))[ok[j,p]].sum() for p in perms[j]]) for j in range(3))))
 return z
def assign(Y,p):
 assert np.all(np.sort(p.reshape(7,30),axis=1)==np.arange(30))
 return Y[np.arange(210)//30,p].reshape(7,30)
def run():
 src={key:read(key) for key in PATH}
 src['ZL_last_alternative']=read('ZL',-1)
 texts={v:[D[k]['join'] for k in KEYS] for v,D in src.items()}
 reps={v:representations(ws) for v,ws in texts.items()}
 summary={}
 for field in ['ascending','plural','mentions_sign','name_lengths','first_figure']:
  Y=targets(field)
  cv=candidate_scores(reps['ZL'],field,Y)
  best=int(np.argmax(cv.round(12)))
  for how,p in [('fixed',FIX),('trained',PERM[best])]:
   y=assign(Y,p)
   held={v:evaluate(z,field,y) for v,z in reps.items()}
   h=held['ZL']
   print(field,how,':',round(h['observed'],6),h.get('correct','-'),h.get('n','-'),round(h.get('null_expected_hits',0),1),round(h['exact_sign_rotation']['p'],5),round(h['physical_ring_rotation']['p'],5),round(h['bonferroni_max_p'],5))
   out={'held':held}
   if how=='trained':out.update(order_index=best,parameters=PARAM[best],training_score=float(cv[best]))
   summary[field+'_'+how]=out
 truth=assign(targets('ascending'),FIX).ravel();words=list(texts['ZL'])
 for i,t in zip(np.flatnonzero(mask),truth):
  if t:words[i]=('qot' if t>0 else 'ain')+words[i][3:]
 positive=evaluate(representations(words),'ascending',truth.reshape(7,30))
 print('planted',positive['correct'],positive['n'],positive['exact_sign_rotation']['p'],positive['physical_ring_rotation']['p'])
 assert positive['correct']>=85
 out={'train':included[:4],'held':test,'loci':KYS,'fixed_degree_zero_based':FIX.tolist(),'bands':BANDS,'models':summary,'planted_timing':positive}
 (BASE/'lapidary.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run()

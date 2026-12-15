"""External historically motivated zodiac tests. See PROTOCOL.md. Only requires numpy."""
from anchors import *
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
np.set_printoptions(precision=5)
SEED=730915
NTRAIN=180
# The LacusCurtius transcription, not a choice among conflicting mss.
# J Jupiter, V Venus, H Mercury, M Mars, S Saturn. Libra's Ptolemaic final S is tested as printed and also as M.
egypt=['J6V6H8M5S5','V8H6J8S5M3','H6J6V5M7S6','M7V6H6J7S4','J6V5S7H6M6','H7V10J4M7S2','S6H8J7V7M2','M7V4H8J5S6','J12V5H4S5M4','H7J7V8S4M4','H7V6J7M5S5','V12J4H3M9S2']
ptolemy=['J6V8H7M5S4','V8H7J7S2M6','H7J6V7M6S4','M6J7H7V7S3','J6H7S6V6M5','H7V6J5S6M6','S6V5H5J8S6','M6V7J8H6S3','J8V6H5S6M5','V6H6J7S6M5','S6H6V8J5M5','V8J6H6M5S5']
def readtable(t):
 return [[int('JVHMS'.index(g)) for g,n in re.findall(r'([JVHMS])([0-9]+)',s) for _ in range(int(n))] for s in t]
def selectors():
 eb=readtable(egypt)
 pb=readtable(ptolemy)
 fix=readtable([s if i!=6 else 'S6V5H5J8M6' for i,s in enumerate(ptolemy)])
 cb=readtable([''.join(f'{g}{n}' for g,n in zip(gs,(8,7,6,5,4))) for gs in ['JVSHM','VSHMJ','SHMJV','MJVSH']]*3)
 for t in (eb,pb,fix,cb):
  assert all(len(x)==30 for x in t)
 ds=np.arange(30)[None,:]; signs=np.array(numbers)[:,None]; o=signs*0+ds
 shift=[0,31,61,92,122,153,184,214,245,275] # days since March 1, through Dec 1
 month=np.array(shift)[(np.array(numbers)+1)%12,None]
 result={'degree':o,'decan':o//10,'continuous7':(signs*30+ds)%7,'decan7':(signs*3+ds//10)%7,
  'egypt':np.array(eb)[numbers], 'ptolemy':np.array(pb)[numbers], 'ptolemy_fix':np.array(fix)[numbers], 'chaldean':np.array(cb)[numbers],
  'dodecat_start':(signs+(2*ds)//5)%12,'dodecat_mid':(signs+(2*ds+1)//5)%12,'weekday':(month+ds)%7}
 for k,x in result.items():assert x.shape==(9,30)
 return result
# Position alternatives all decided independently of labels
def orderings(data):
  keys=[k for s in numbers for f in folio if folio[f]==s for band in data[f] for k in band]
  assert len(keys)==270
  # ZL: dark then light Aries, light then dark Taurus.
  perms=[]; params=[]
  for ra,rt,ri in itertools.product([False,True],repeat=3):
   ordered=[]
   for s in numbers:
    fs=[f for f in folio if folio[f]==s]
    if s==0 and ra or s==1 and rt: fs=fs[::-1]
    for f in fs:
     rings=data[f][::-1] if ri else data[f]
     ordered.extend(k for ring in rings for k in ring)
   p=np.argsort([keys.index(k) for k in ordered])%30
   for d in [1,-1]:
    for offset in range(30):
     perms.append((p*d+offset)%30)
     params.append([ra,rt,ri,d,offset])
  return keys,np.array(perms),params
def kgram(words):
 # binary n-gram representation, no learned dictionary weights or class prior
 grams=[{s[i:i+n] for s in ['^'+w+'$'] for n in [1,2,3] for i in range(len(s)-n+1)} for w in words]
 allg=sorted(set.union(*grams)); gmap={g:i for i,g in enumerate(allg)}
 X=np.zeros((len(words),len(allg)))
 for j,gs in enumerate(grams): X[j,[gmap[g] for g in gs]]=1./math.sqrt(len(gs))
 K=X@X.T
 K=K.reshape(9,30,9,30)
 # Double centering removes a constant offset from each sign/feature,
 # leaving no advantage to assigning a whole folio the same category.
 K=K-K.mean(axis=1,keepdims=True)
 K=K-K.mean(axis=3,keepdims=True)
 return K.reshape(270,270)
def labelsets(seq,perm):
 return seq[np.arange(270)//30,perm]
def train(K,Y):
 # Leave a whole sign out, not a random 1/6 of labels. For each held
 # label average its similarities to OTHER training signs bearing that class.
 scores=np.zeros(len(Y))
 ix=np.arange(180)
 for i in range(6):
  test=ix[30*i:30*i+30]; tr=ix[ix//30!=i]
  same=(Y[:,test,None]==Y[:,None,tr])
  assert same.sum(axis=2).min()>0
  scores+=(np.einsum('aij,ij->ai',same,K[np.ix_(test,tr)]) / same.sum(axis=2)).sum(axis=1)
 scores=scores/180
 # Avoid floating-point tie resolution for equivalent class permutations
 return int(np.argmax(scores.round(12))),scores
def held(K,y,panel_sizes,seed=SEED):
 train_classes=y[:NTRAIN]
 held_classes=y[NTRAIN:]
 hit=np.eye(y.max()+1)[train_classes]
 assert hit.sum(axis=0).min()>0
 logits=K[NTRAIN:,:NTRAIN] @ (hit/hit.sum(axis=0))
 perf=logits[np.arange(90),held_classes]
 pred=logits.argmax(axis=1)
 ncorrect=int(sum(pred==held_classes))
 def shifted_stats(group):
  # Keep test labels fixed; rotate the template relative to them.
  rows=np.array(group)
  shifts=(np.arange(len(group))[:,None]+np.arange(len(group))[None,:])%len(group)
  cls=held_classes[rows[shifts]]
  return logits[rows[None,:],cls].sum(axis=1),(pred[rows[None,:]]==cls).sum(axis=1)
 def summarize(dist,randomized):
  plus=int(randomized); b=sum(dist>=np.sum(perf)-1e-10)
  return dict(p=float((b+plus)/(len(dist)+plus)),N=len(dist),mean=float(dist.mean()/90),sd=float(dist.std()/90),q95=float(np.quantile(dist,.95)/90))
 groups=[np.arange(30*i,30*i+30) for i in range(3)]
 shifts=[shifted_stats(g) for g in groups]
 full=sum(np.reshape(z[0],[30 if j==i else 1 for j in range(3)]) for i,z in enumerate(shifts)).ravel()
 # separate rotations of each actual ring, including the short top rows
 rng=np.random.default_rng(seed)
 N=49999
 null=np.zeros(N)
 begin=0
 for n in panel_sizes:
  arr,_=shifted_stats(range(begin,begin+n)); begin+=n
  null+=arr[rng.integers(n,size=N)]
 assert begin==90
 # Expected number correct for sign-specific class distributions
 rand=sum(z[1].mean() for z in shifts)
 return dict(mean_score=float(perf.mean()),correct=ncorrect,by_sign=[int(k) for k in (pred==held_classes).reshape(3,30).sum(axis=1)],baseline=float(rand),exact_sign_rotation=summarize(full,False),physical_ring_rotation=summarize(null,True),predicted=pred.tolist(),expected=held_classes.tolist())
def run():
 datasets={v:read(v) for v in PATH}
 panels0=panels(datasets['ZL'])
 sizes=[len(b) for f in ('f72v1','f73r','f73v') for b in panels0[f]]
 keys,perms,params=orderings(panels0)
 for l in datasets.values():assert panels(l)==panels0
 print('Held signs:',[signs[i] for i in numbers[6:]],'Individual band sizes:',sizes)
 texts={v:[data[k]['join'] for k in keys] for v,data in datasets.items()}
 ZL=read('ZL',-1)
 texts['ZL_last_alternative']=[ZL[k]['join'] for k in keys]
 ks={v:kgram(s) for v,s in texts.items()}
 summary={}
 for model,seq in selectors().items():
  Y=labelsets(seq,perms)
  best,scores=train(ks['ZL'],Y)
  y=Y[best]
  results={v:held(K,y,sizes) for v,K in ks.items()}
  z=results['ZL']
  print(model, 'CV',format(scores[best],'.4f'),'params',params[best],'correct/90',z['correct'],'vs',format(z['baseline'],'.1f'),'p1/p2',round(z['exact_sign_rotation']['p'],4),round(z['physical_ring_rotation']['p'],4),'sensitivity',','.join(str(round(r['physical_ring_rotation']['p'],4)) for v,r in results.items() if v!='ZL'))
  # deterministic inverse mapping: same surface string cannot stand for two different class values
  constraints=[]
  for yy in Y:
   co=collections.defaultdict(collections.Counter)
   for word,c in zip(texts['ZL'],yy):co[word][int(c)]+=1
   constraints.append(sum(sum(ct.values())-max(ct.values()) for ct in co.values()))
  summary[model]=dict(candidates=len(Y),distinct_labellings=len(np.unique(Y,axis=0)),best=best,params=params[best],train_score=scores[best],held=results,best_case_conflicting_tokens=min(constraints))
 # positive control: restore the first 3 glyphs (or whole label if smaller)
 # with a class-specific code at p=1, p=0.5 and p=0.25 of label locations.
 Y=labelsets(selectors()['egypt'],perms)
 gold=Y[0]
 rng=np.random.default_rng(SEED)
 visible=rng.random(len(gold))
 pos={}
 for rate in (1.0,0.5,0.25):
  labels=[('qot','ain','she','dar','ckh')[int(c)]+w[3:] if r<rate else w for c,w,r in zip(gold,texts['ZL'],visible)]
  K=kgram(labels)
  b,sc=train(K,Y)
  h=held(K,Y[b],sizes)
  pos[str(rate)]=dict(changed=int((visible<rate).sum()),ids_set=int(b),params=params[b],agreement_with_planted=int(sum(Y[b]==gold)),correct_to_truth=int(sum(np.array(h['predicted'])==gold[180:])),held=h)
  print('planted',rate,params[b],pos[str(rate)]['agreement_with_planted'],pos[str(rate)]['correct_to_truth'],h['physical_ring_rotation']['p'])
 for val in summary.values():
  r=val['held']['ZL']
  r['bonferroni_max_p']=float(min(1,len(summary)*max(r['exact_sign_rotation']['p'],r['physical_ring_rotation']['p'])))
 out={'seed':SEED,'holdout_labels':keys[180:],'train_labels':keys[:180],'band_sizes':sizes,'models':summary,'positive_control':pos,'trial_parameters':['reverse_aries_pages','reverse_taurus_pages','reverse_band_order','direction','phase']}
 (BASE/'degrees.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':run()

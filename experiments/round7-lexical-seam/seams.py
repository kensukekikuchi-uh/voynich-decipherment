"""A blinded predictor of new 4+4 letter seams. Inputs and tests are specified in protocol.md."""
from pathlib import Path
import os,sys
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
BASE=Path(__file__).resolve().parent;ADJ=BASE.parent/'round6-adjacent-ink';sys.path.insert(0,str(ADJ))
from index import *
import gzip,math
from scipy.optimize import minimize
from scipy.special import expit
assert sha(BASE/'protocol.md')=='6070ffaa6793b9590b6d6aa7d2875933579d9bac99a3ca1addf5ade57c9931c4'
for row in (ADJ/'SHA256SUMS').read_text().splitlines():
 h,n=row.split('  ');assert h==sha(ADJ/n)
assert sha(ADJ/'SHA256SUMS')=='88800100087c2e5750cc5d7f908e4fd898196b085b8cf2be924177b26c35d916'
FACES='f103r f103v f105r f105v f106r f106v f107r f107v f111r f111v f114r f114v f115v f116r'.split()
FP=[(a,b)for a in range(5)for b in range(5)if 0<a+b<8]
assert len(FP)==23
MODELS=['F','R','W'];LABELS=['frequency','role','whole']
def dumps(path,obj):
 data=(json.dumps(obj,sort_keys=True,indent=1,ensure_ascii=False,allow_nan=False)+'\n').encode()
 if '--make'in sys.argv:path.write_bytes(data)
 else:assert data==path.read_bytes(),path
def sites_ger():
 for witness in ('F219','F069','F167','F001'):
  rows,_=refr(witness);target=witness=='F001'
  for row in rows:
   for n,r in enumerate(runs(row)):
    for i in range(4,len(r.glyph)-3):
     A=r.glyph[i-4:i];B=r.glyph[i:i+4];loc=row.loc+':'+str(n)+':'+str(i-1)
     y=int(i in r.cut)
     a= -1 if i==4 else int(i-4 in r.cut and i in r.cut and all(k not in r.cut for k in range(i-3,i)))
     b= -1 if i+4==len(r.glyph)else int(i+4 in r.cut and i in r.cut and all(k not in r.cut for k in range(i+1,i+4)))
     yield witness,loc,str((row.f-1)//8),A+B,y,a,b,target
def sites_vms():
 meta=triples.meta();A=ink.parse(triples.source(V['ZL']))
 order=sorted(A,key=lambda l:(int(re.match(r'f(\d+)',l)[1]),l.split('.')[0][-1],int(l.split('.')[1])))
 for loc in order:
  pg=loc.split('.')[0]
  if not re.fullmatch(r'f\d+[rv]',pg):continue
  f,side=int(pg[1:-1]),pg[-1]
  if (f,side)not in meta:continue
  L=A[loc];q,illus,lang,_,bf=meta[f,side];test=pg in FACES
  if test:assert q=='T'and L.hand=='3'
  elif f==10 or q not in list('ABCDEFG')+['O','Q','S']or L.hand not in ['1','2','4','5']:continue
  s=L.letters
  for i in range(4,len(s)-3):
   w=s[i-4:i+4]
   if '?'in w or ink.FIGURE in L.mark[i-4:i+3]or w[2:4]=='ol':continue
   def alone(start):
    if start<1 or start+4>=len(s)or '?'in s[start-1:start+5]:return -1
    m=L.mark[start-1:start+4]
    if len(m)!=5 or any(k not in(0,1)for k in m):return -1
    return int(m==[1,0,0,0,1])
   # No test mark or adjacent division provided to predictors.
   if test:y=a=b=-1
   else:y=L.mark[i-1]if L.mark[i-1]in(0,1)else -1;a=alone(i-4);b=alone(i)
   yield q,loc+':'+str(i-1),q+bf,tuple(w),y,a,b,test
def logodds(p):return np.log(p/(1-p))
def rawtable(sites):
 labels=sorted({u for s in sites for u in s[3]});code={c:i+1 for i,c in enumerate(labels)}
 assert len(labels)<256,len(labels)
 X=np.asarray([[code[t]for t in s[3]]for s in sites],dtype=np.uint8)
 g,idx=np.unique([s[0]for s in sites],return_inverse=True)
 y,A,B,te=np.asarray([s[4:]for s in sites],dtype='i1').T
 te=te.astype(bool)
 assert len(np.unique(idx[te]))==1
 return X,g,idx,y,A,B,te
def design(sites):
 X,groups,idx,y,L,R,te=rawtable(sites)
 n=len(y);m=len(groups)
 # compressed counts by (window class, source). Targets subtract themselves and can never inform a feature.
 def cat(z):return np.unique(z,return_inverse=True)[1].ravel()
 center=np.arange(n)
 def crosstab(keys,weight=None):
  width=int(keys.max())+1
  coded=keys*m+idx
  T=np.bincount(coded,weights=weight,minlength=width*m).reshape(width,m)
  return T.sum(axis=1)[keys]-T[keys,idx]
 def mt(keys,weight=None):return crosstab(keys,np.asarray((~te)if weight is None else (weight*(~te)),dtype='f8'))
 W=X.copy().view(np.uint64).ravel();codes=cat(W)
 other=mt(codes)
 train=(~te)&(y>=0)&(other==0)
 cand=te&(other==0);chosen=np.flatnonzero(cand);_,a=np.unique(W[chosen],return_index=True);test=chosen[np.sort(a)]
 assert not np.intersect1d(W[test],W[~te]).size
 assert len(np.unique(W[test]))==len(test)
 assert all(sites[j][3]==tuple(sites[j][3])for j in test[:100])
 keep=np.r_[np.flatnonzero(train),test]
 specs={'all':len(y),'train':int(train.sum()),'target':int(te.sum()),'seen_sequence':int((te&(other>0)).sum()),'within_repeated':int(cand.sum()-len(test)),'eligible':len(test),'source':{}}
 for n0,g in enumerate(groups):
  if not te[idx==n0].any():specs['source'][str(g)]=dict(training=int((train&(idx==n0)).sum()),all=int((idx==n0).sum()))
 print(specs,flush=True)
 Z=np.zeros(n,dtype='i8')
 pbase=(mt(Z,y==1)+.5)/(mt(Z,y>=0)+1)
 arole=(mt(Z,L==1)+mt(Z,R==1)+.5)/(mt(Z,L>=0)+mt(Z,R>=0)+1)
 freq=[];role=[];whole=[]
 for l,r in FP:
  # Native byte order does not matter for exact equality.
  z=np.zeros_like(X);z[:,4-l:4+r]=X[:,4-l:4+r]
  keys=cat(z.view(np.uint64).ravel())
  cnt=mt(keys);cut=mt(keys,y==1);known=mt(keys,y>=0)
  prop=(cut+5*pbase)/(known+5)
  freq.append(np.log1p(cnt[keep]));role.append(logodds(prop[keep]))
  if l+r==4 and not l*r:
   valid=L if l else R
   out=mt(keys,valid==1)[keep];den=mt(keys,valid>=0)[keep]
   prob=(out+5*arole[keep])/(den+5)
   whole.append((out,prob))
 # FP enumerates 0+4 before 4+0.
 (a,p),(b,q)=whole[::-1]
 wf=[np.log1p(a),logodds(p),np.log1p(b),logodds(q),p*q,((a>0)&(b>0)).astype('f8')]
 D=np.column_stack(freq+role+wf);assert np.isfinite(D).all()
 m0=train.sum()
 return D[:m0],y[train].astype('f8'),D[m0:],test,specs,np.column_stack([a[m0:],b[m0:]]).astype('i8')
def regress(T,y,H):
 mean=T.mean(axis=0);st=T.std(axis=0);st[st==0]=1
 def use(z):return np.column_stack([np.ones(len(z)),np.clip((z-mean)/st,-5,5)])
 a=use(T);b=use(H);k=a.shape[1];penalty=np.full(k,10.);penalty[0]=0
 def val(z):
  score=a@z;v=np.logaddexp(0,score)-score*y
  return v.sum()+.5*np.dot(z*z,penalty),a.T@(expit(score)-y)+z*penalty
 fit=minimize(val,np.zeros(k),jac=True,method='L-BFGS-B',options={'ftol':1e-12,'gtol':1e-7,'maxiter':600,'maxcor':30})
 assert fit.success,fit.message
 def rd(z):return np.round(z,9).tolist()
 return b@fit.x,dict(shift=rd(mean),scale=rd(st),b=rd(fit.x),iterations=int(fit.nit))
def model(ger=True):
 sites=list(sites_ger()if ger else sites_vms());T,y,H,idx,summ,lex=design(sites)
 weights={};pred=[]
 for model,n in zip(MODELS,[23,46,52]):
  p,w=regress(T[:,:n],y,H[:,:n]);weights[model]=w;pred.append(p)
 scans=[]
 for j,u in enumerate(idx):
  group,loc,block,w,v,l,r,te=sites[u];assert te
  if not ger:assert (v,l,r)==(-1,-1,-1)
  assert len(w)==8
  # German row strings not distributed; only a hash of central letters is needed to rerun comparisons.
  ch=''.join(w[2:6]);cx=hashlib.sha256(ch.encode()).hexdigest()[:16]if ger else ch
  rec=dict(loc=loc,block=block,cx=cx,score=[round(float(p[j]),8)for p in pred],seen=lex[j].tolist())
  if not ger:rec['word']=''.join(w)
  else:rec['answer']=int(v)
  scans.append(rec)
 return dict(positions=FP,models=weights,counts=summ),scans
def store(name,pred):
 txt=(''.join(json.dumps(r,sort_keys=True,ensure_ascii=False,separators=(',',':'))+'\n'for r in pred)).encode()
 path=BASE/(name+'.jsonl.gz')
 if '--make'in sys.argv:path.write_bytes(gzip.compress(txt,compresslevel=7,mtime=0))
 else:assert gzip.decompress(path.read_bytes())==txt
 return hashlib.sha256(txt).hexdigest()
def read(name):
 return [json.loads(t)for t in gzip.decompress((BASE/(name+'.jsonl.gz')).read_bytes()).splitlines()]
def flips(d):
 d=np.asarray([t for t in d if abs(t)>1e-12]);assert len(d)<17
 if not len(d):return 1.
 vec=np.array(list(itertools.product((-1,1),repeat=len(d))),dtype='f8')
 return float(np.mean((vec@d)>=d.sum()-1e-11))
def evaluate(pred):
 group=defaultdict(list);allvals=[]
 for f in pred:
  assert f['answer']in (0,1)
  group[f['block'],f['cx']].append(f);allvals.append((f['answer'],*f['score']))
 byblock=defaultdict(list);num=0;contexts=set();count=0
 for (block,cx),rows in sorted(group.items()):
  x=np.asarray([(p['answer'],*p['score'])for p in rows])
  i=x[x[:,0]==1,1:];j=x[x[:,0]==0,1:]
  if not len(i)*len(j):continue
  count+=len(i)+len(j)
  dx=i[:,None,:]-j[None,:,:]
  loss=np.logaddexp(0,-dx)/math.log(2)
  win=(dx>0)+.5*(dx==0)
  num+=len(i)*len(j);contexts.add(cx)
  byblock[block].append((loss.mean(axis=(0,1)),win.mean(axis=(0,1))))
 print('matched',len(byblock),'blocks',len(contexts),'contexts',num,'pairs')
 summary={};outcomes=[]
 for label,z in sorted(byblock.items()):
  loss,win=np.mean(z,axis=0);outcomes.append(loss)
  summary[label]=dict(loss=loss.tolist(),win=win.tolist(),strata=len(z))
 if not outcomes:return dict(effective=False,passing=[])
 x=np.asarray(allvals);raw=np.mean(np.logaddexp(0,x[:,1:])-x[:,:1]*x[:,1:],axis=0)/math.log(2)
 accuracy=np.mean((x[:,1:]>0)==x[:,:1],axis=0)
 L=np.array(outcomes);use=L.mean(axis=0).tolist();suff=len(summary)>=5 and len(contexts)>=8 and num>=50
 contrasts={}
 for name,i,j in [('W_vs_R',1,2),('R_vs_F',0,1)]:
  d=L[:,i]-L[:,j];prob=flips(d);im=float(d.mean());print(name,round(im,6),prob,d)
  contrasts[name]=dict(gain_bits=im,p=prob,pass_gate=bool(suff and im>=.01 and prob<=.05),positive_blocks=int(sum(d>0)))
 return dict(available=len(pred),wide=int(x[:,0].sum()),narrow=int((x[:,0]==0).sum()),raw_bits=raw.tolist(),raw_accuracy=accuracy.tolist(),effective=suff,
  nsites_matched=count,n_pairs=num,n_contexts=len(contexts),n_strata=sum(map(len,byblock.values())),blocks=summary,matched_loss=use,matched_accuracy=np.mean([r['win']for r in summary.values()],axis=0).tolist(),contrasts=contrasts,passing=sorted(k for k,u in contrasts.items()if u['pass_gate']))
def main():
 ger='--vms'not in sys.argv;name='ref'if ger else 'vo'
 if not ger:
  assert json.loads((BASE/'ref.json').read_text())['benchmark']['passing'],'control did not pass'
 p,rec=model(ger);p['plain_sha256']=store(name+'-prediction',rec)
 if ger:p['benchmark']=evaluate(rec)
 dumps(BASE/(name+'.json'),p)
if __name__=='__main__':main()

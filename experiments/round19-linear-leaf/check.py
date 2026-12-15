"""Blind width comparison. Single page per observation. No imputation in primary test."""
from ledger import *
def input0(n):
 x=''.join((H/n).read_text().split())
 assert len(x)==122 and set(x)<=set('1234?')
 return {k:x[ix['index']-1] for k,ix in imgs.items()}
A=input0('A.txt');B=input0('B.txt')
def binary(D,t):return {k:int(v)>t for k,v in D.items() if v!='?'}
def both(t):
 x=binary(A,t);y=binary(B,t)
 return {k:v for k,v in x.items() if y.get(k)==v}
views={'both':both(2),'A':binary(A,2),'B':binary(B,2),'loose':both(1)}
def agree():
 x,y=views['A'],views['B']
 common=set(x)&set(y)
 c=Counter((x[p],y[p]) for p in common)
 n=len(common)
 po=(c[True,True]+c[False,False])/n
 pe=sum(sum(x[p]==k for p in common)*sum(y[p]==k for p in common) for k in (True,False))/n**2
 return {'n_shared':n,'both_thin':c[True,True],'both_other':c[False,False],'a_yes_b_no':c[True,False],'a_no_b_yes':c[False,True],'agree':po,'kappa':(po-pe)/(1-pe) if pe<1 else None}
def summarize(dt,scope,labels):
 t=statistic(dt,scope,labels)
 missing_pos=sum(dt[p]['token']>0 for p in t['missing'])
 t['unknown_ty']=missing_pos
 if t['n_ty']+missing_pos:
  t['PPV_bounds']=[j/(t['n_ty']+missing_pos) for j in (t['cells'][0],t['cells'][0]+missing_pos)]
 return t
def results():
 z={'blind':{'A':A,'B':B,'both':views['both']},'agreement':agree()}
 # First use the archive words without changing its segmentation. Verify that all rows used have ordinary text in this source.
 for m,dt in M.items():
  dd={p:(obs if M['RF'][p]['n'] else {'n':0,'token':0}) for p,obs in dt.items()}
  z[m]={v:{k:summarize(dd,g,y)for k,g in groups.items()}for v,y in views.items()}
  z[m]['no_running_text']=sorted(p for p in F if not M['RF'][p]['n'])
  print(m,[(k,t['cells'],t['unknown_ty'],round(t['one'],4)) for k,t in z[m]['both'].items()])
 return z
if __name__=='__main__':
 d=results();print('agreement',d['agreement'])
 for q in ['A','B','both','loose']:
  s=d['Public'][q];print(q,[(k,t['cells'],t['n'],round(t['one'],6)) for k,t in s.items()])
 for p in F:
  if any(mm[p]['token'] for mm in M.values()) or views['both'].get(p):
   print(p,imgs[p]['index'],classes.get(p),A[p],B[p],''.join(str(mm[p]['token']) for mm in M.values()))
 print('no RF P0',d['Public']['no_running_text'])
 out=H/'result.json';out.write_text(json.dumps(d,indent=1,sort_keys=True)+'\n');print(sha(out))

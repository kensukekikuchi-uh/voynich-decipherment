"""Apply frozen signatures unchanged; weak segmentation or substring ≠ whole-token success."""
from crib import *
def find(tgt,mode,w,ver):
 test=validation[tgt];positive=set(test+training[tgt]+['f17r'])
 expected={f:[] for f in set(neg+list(positive))}
 labels={};cont=[];other=[];counts={}
 for f,n,cl,t in stream(ver):
  z=count(t,w,mode)
  if not z:continue
  counts[cl]=counts.get(cl,0)+z
  if cl=='L':labels[f]=labels.get(f,0)+z
  if f in expected:
   expected[f].append([n,cl,z])
   if tgt=='T' and w in ('aram','daram'):
    if mode=='sub':
     x=tokens(t,'sub')[0];u=x.find(w)
     cont.append([n,cl,x[max(0,u-4):u]+'['+w+']'+x[u+len(w):u+len(w)+4],count(t,w,'full'),count(t,w,'cut')])
  elif tgt=='T':other.append([n,cl,z])
 def eligible(f):
  return sum(k for l,cls,k in expected[f]if (f not in (neg+['f17r']) or cls=='P') and (tgt!='T' or f not in test or cls=='L'))
 h=[eligible(f)for f in test]
 full=eligible('f17r')==1 and sum(map(eligible,neg))==0 and all(map(eligible,training[tgt]))
 return {'fixed_prediction':w,'forms_train':full,'test_counts':h,'all_test':all(h),'eligible_everywhere':full and all(h),'elsewhere_by_class':counts,'all_L_folios':labels if tgt=='T' else len(labels),'all_nontraining_hits':other,'origin_and_test':{f:expected[f] for f in sorted(positive)},'T_neighbors':cont}
def evaluate():
 reg=read('training.json');out={}
 for k in training:
  assert train(k)==reg[k]
  out[k]={}
  for mode,a in reg[k]['modes'].items():
   out[k][mode]={}
   for item in a['eligible']:
    w=item['candidate']
    out[k][mode][w]={v:find(k,mode,w,v) for v in ('ZL','IT','VT','RF')}
 # Diagnostic only: complete word originally forecast but excluded by training.
 out['predeclared_ineligible']={m:find('T',m,'daram','ZL')for m in ['full','cut','sub']}
 return out
if __name__=='__main__':
 lock();out=evaluate();save('validation.json',out)
 for k in training:
  for mode,d in out[k].items():print(k,mode,[(n,x['ZL']['test_counts']) for n,x in d.items()])
 for v,row in out['T']['sub']['aram'].items():print(v,row['T_neighbors'],row['all_nontraining_hits'][:12])

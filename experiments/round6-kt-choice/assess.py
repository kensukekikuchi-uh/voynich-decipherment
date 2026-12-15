"""MS408 k vs t: one blind context score. Run only in a fresh copy of this folder."""
import os,sys,itertools,json,math,random,numpy as np,collections
import carrier as c
import ranklaw as k
from pathlib import Path
D=Path(__file__).resolve().parent
TRAIN=c.vienna('ONB_4135');VIENNA=c.vienna('ONB_4680')
v_scores=c.predict(TRAIN,VIENNA)
pools=[[s for s,o in zip(v_scores,VIENNA)if o.y==i] for i in (0,1)]
def simulate(trial):
 # Pseudo-cases use the *same* VMS cell label counts. Within each cell and role, resample
 # held-out Vienna scores without replacement; across cells reuse is allowed.
 r=random.Random(14110631)
 ids=collections.defaultdict(list)
 for i,o in enumerate(trial):ids[o.cell,o.y].append(i)
 s=[0]*len(trial)
 assert all(len(pools[y])>=len(xs)for (g,y),xs in ids.items())
 vals=[]
 for rep in range(129):
  for (g,y),xx in ids.items():
   for i,score in zip(xx,r.sample(pools[y],len(xx))):s[i]=score
  if not rep:
   example=k.diagnose(k.prep(s,trial))
   assert example['AUC'] is not None
  else:
   tab=collections.defaultdict(lambda:[[],[]])
   for t,j in zip(trial,s):tab[t.cell][t.y].append(j)
   u=v=0
   for left,right in tab.values():
    if not left or not right:continue
    u+=sum(2*(a>b)+(a==b)for a in right for b in left)
    v+=len(left)*len(right)
   assert v==example['pairs'];vals.append(u/(2*v))
 return dict(first=example,nMore=len(vals),range=np.quantile(vals,[0,.05,.5,.95,1]).tolist(),sha=c.sha(json.dumps(vals).encode()))
def evaluate(a,b,simulation=False):
 scores=c.predict(a,b)
 p=k.diagnose(k.prep(scores,b),simulation)
 p['training']=c.fingerprint(a);p['evaluation']=c.fingerprint(b);ct={t.context for t in a};wm={t.masked for t in a}
 p['unseenContexts']=sum(o.context not in ct for o in b)
 p['unseenWords']=sum(o.masked not in wm for o in b)
 p['scoreHash']=c.sha('\n'.join(map(str,scores)).encode())
 return p
def report(label,x):
 print(label,x['training']['N'],x['evaluation']['N'],x['N'],x['n1'],x['pairs'],'auc',x['AUC'],'p',x['twoSidedP'],'flip',x.get('leafFlip'),'power',x['power'],'sim',x.get('syntheticAlias',{}).get('extreme'),flush=True)
def main():
 out={'toy':k.brute(),'complete':{},'diplomacy':{},'matched':{}}
 va=out['vienna']=evaluate(TRAIN,VIENNA,True);report('Vienna',va)
 actual=c.venice()
 for name,a in actual['fit'].items():
  v=out['diplomacy'][name]=evaluate(a,actual['test'][name],True)
  report(name,v)
 for tag in c.SRC:
  groups=c.vms(tag);r=out['complete'][tag]={}
  for t in ('B2','S3','H1'):
   trial=groups[t];fit=groups['fit'];r[t]={}
   unseen={o.masked for o in fit}
   for typ,a,b in [('all',fit,trial),('dedup',c.dedup(fit),c.dedup(trial)),('novel',fit,[o for o in trial if o.masked not in unseen])]:
    d=r[t][typ]=evaluate(a,b,tag=='ZL'and typ=='all')
    report(tag+'/'+t+'/'+typ,d)
   if tag=='ZL'and t!='H1':
    x=out['matched'][t]=simulate(trial)
    print('matched',t,x['first']['AUC'],x['first']['twoSidedP'],x['range'],flush=True)
    assert r[t]['all']['pairs']==x['first']['pairs']and r[t]['all']['n1']==x['first']['n1']
 d=out['complete']['ZL']
 for flag in ('all','dedup','novel'):
  r=[d[t][flag]for t in ('B2','S3')]
  out['gate_'+flag]=all(k['twoSidedP']<=.01 for k in r)and (r[0]['AUC']-.5)*(r[1]['AUC']-.5)>0
 out['gate']=out['gate_all']and out['gate_dedup']and (d['B2']['all']['AUC']-.5)*(d['B2']['dedup']['AUC']-.5)>0
 print('gates',[(k,v)for k,v in out.items()if k.startswith('gate')],flush=True)
 f=json.dumps(out,sort_keys=True,indent=1)+'\n'
 if '--check'in sys.argv:
  assert (D/'scores.json').read_text()==f
 else:(D/'scores.json').write_text(f)
 print('SHA:',c.sha(f.encode()))
if __name__=='__main__':main()


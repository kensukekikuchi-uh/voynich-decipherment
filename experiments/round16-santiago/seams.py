"""Auxiliary seam estimates: target native IIIF region, controls from precomputed raw measurements."""
import json,io
from blind import *
from ink import groups_mask,measure_line,probe
from prepare import digest
READINGS={'source':'JW?J ?WWW JJWW WWWW JWW','parallel':'JW?J JWWW JJWW WWWW JWW'}
def vote(z):return 'W' if z>=.525 else 'J'
def fragment(q):
 with zipfile.ZipFile(MAP)as z:
  code,dx,dy=WINDOW[q['page']]
  target=ST/'details'/(code+'.jpg')
  raw=np.asarray(Image.open(target).convert('L'))
  assert raw.shape==(260,900)
  focal=[]
  # Locate the panel mask by its indexed page name, irrespective of the unfolded image ID.
  mname='glyph-map/masks/'+q['key'][0]+'.npz'
  with np.load(io.BytesIO(z.read(mname)),allow_pickle=False)as m:
   for label,img,X,Y in groups_mask(m):
    if label==q['label'] and img==q['page']:
     keep=(X>=dx)&(X<dx+900)&(Y>=dy)&(Y<dy+260)
     focal.append((X[keep].astype('i4')-dx,Y[keep].astype('i4')-dy))
  assert len(focal)==1
  X,Y=focal[0]
  xl,h,dice,stats=measure_line(X,Y,raw)
  d={k:round(float(probe(stats[k],np.array([q['xc']-dx-xl,q['xd']-dx-xl]),h)[0][0]),6) for k in ['dark','raw','light']}
  return dict(sha=digest(target),url=q['url'].replace('full/full',f'{dx},{dy},900,260/full'),registered_h=q['height'],regional_h=h,dice=float(dice),width_ratios=d,width_px=round(d['raw']*h),prediction=vote(d['raw']))
def run():
 pk=json.load(open('panel.json'));p,m=points()
 npos=[];correct=Counter();targets=[]
 for i,k in enumerate(p):
  q=pk[i];assert list(k)==q['key']
  val={who:res.replace(' ','')[i]for who,res in READINGS.items()}
  if q['target']:
   pred=fragment(q)
   targets.append(dict(index=i+1,label=q['label'],readers=val,**pred))
   npos.append('X')
  else:
   gold='W' if q['refs'][0]==1 else 'J'
   npos.append(gold)
   for who,reply in val.items():
    if reply==gold: correct[who]+=1
   if vote(m[k]['raw_gap'])==gold:correct['ink']+=1
 for q in targets:
  q['clear_predefined_reader_gate']=all(correct[p]>=13 for p in READINGS) and all(v==q['prediction'] for v in q['readers'].values())
  q['also_stable_at_other_thresholds']=q['clear_predefined_reader_gate'] and all(vote(z)==q['prediction'] for z in q['width_ratios'].values())
 return {'N_control':16,'control':''.join(npos),'reads':READINGS,'n_correct':dict(correct),'target':targets}
if __name__=='__main__':
 ans=run();print(ans)
 with open('seams.json','w')as f:json.dump(ans,f,sort_keys=True,indent=2)

